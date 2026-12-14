"""CP08D. Limited QuickTime reader for the local corpus. No decoder, no audio extraction."""
import struct
from collections import Counter
from itertools import accumulate

from ...fortaleza_08c.mov import boxes, header, moov


def require(condition, message):
    if not condition:
        raise ValueError(message)


def entries(buf, fmt):
    size = struct.calcsize(fmt)
    require(len(buf) >= 8 and buf[:4] == bytes(4), "Unsupported table header")
    count = int.from_bytes(buf[4:8], "big")
    require(len(buf) == 8 + size*count and count > 0, "Table length")
    return list(struct.iter_unpack(fmt, buf[8:]))


def clocks(stts, ctts, count, duration):
    """QuickTime version 0, signed composition offsets. Results in decode order."""
    require(0 < count <= 100000, "Unsupported sample count")

    def expand(buf, fmt):
        pairs = entries(buf, fmt)
        require(all(n > 0 for n, _ in pairs) and sum(n for n, _ in pairs) == count,
                "Inconsistent sample count")
        return [v for n, v in pairs for _ in range(n)]

    steps = expand(stts, ">II")
    require(min(steps) > 0 and sum(steps) == duration, "Inconsistent duration")
    dts = list(accumulate(steps[:-1], initial=0))
    offsets = expand(ctts, ">Ii") if ctts is not None else [0]*count
    pts = [d + o for d, o in zip(dts, offsets, strict=True)]
    require(min(pts) == 0 and max(pts) < duration and len(set(pts)) == count, "Invalid CT")
    return dts, pts, offsets


def sei_types(unit):
    """Read payload type and length, discard payload contents."""
    rbsp = unit[2:].replace(b"\x00\x00\x03", b"\x00\x00")
    pos = 0

    def value():
        nonlocal pos
        v = 0
        while pos < len(rbsp):
            x = rbsp[pos]
            v += x
            pos += 1
            if x < 255:
                return v
        raise ValueError("Incomplete SEI")

    while rbsp[pos:] != b"\x80":
        kind, size = value(), value()
        pos += size
        require(pos < len(rbsp), "SEI length")
        yield kind


def unit_type(unit, sei):
    require(len(unit) >= 2 and unit[0] < 128 and unit[1] & 7, "NAL header")
    kind = unit[0] >> 1
    if sei is not None and kind in (39, 40):
        sei.update(sei_types(unit))
    return kind


def nal_types(buf, length=4, sei=None):
    types = []
    pos = 0
    while pos < len(buf):
        require(pos+length <= len(buf), "NAL prefix")
        size = int.from_bytes(buf[pos:pos+length], "big")
        pos += length
        require(2 <= size <= len(buf)-pos, "NAL length")
        types.append(unit_type(buf[pos:pos+size], sei))
        pos += size
    require(any(kind < 32 for kind in types), "Missing VCL sample")
    return types


def configuration(buf, sei):
    require(len(buf) >= 23 and buf[0] == 1, "hvcC header")
    length = (buf[21] & 3) + 1
    require(length in (1, 2, 4), "NAL prefix length")
    types = Counter()
    pos = 23
    for _ in range(buf[22]):
        require(pos+3 <= len(buf), "hvcC array")
        kind, n = struct.unpack_from(">BH", buf, pos)
        pos += 3
        for _ in range(n):
            require(pos+2 <= len(buf), "hvcC unit")
            size = int.from_bytes(buf[pos:pos+2], "big")
            pos += 2
            require(2 <= size <= len(buf)-pos, "hvcC size")
            require(unit_type(buf[pos:pos+size], sei) == kind & 63, "hvcC type")
            types[kind & 63] += 1
            pos += size
    require(pos == len(buf), "hvcC trailing bytes")
    return length, types


def data_range(f):
    """Accept a single non-fragmented, self-contained movie with ordinary atom sizes."""
    end = f.seek(0, 2)
    f.seek(0)
    ranges = []
    movie_count = 0
    while f.tell() < end:
        size, tag = struct.unpack(">I4s", f.read(8))
        start = f.tell()
        require(8 <= size <= end-start+8 and tag in (b"ftyp", b"wide", b"free", b"moov", b"mdat"),
                "Unexpected top-level atom")
        if tag == b"mdat":
            ranges.append((start, start+size-8))
        movie_count += tag == b"moov"
        f.seek(size-8, 1)
    require(len(ranges) == 1 and movie_count == 1, "Unexpected movie layout")
    return ranges[0]


def sample_ranges(table, bounds):
    """Resolve stsc + stco + stsz, reject excess, missing or overlapping samples."""
    buf = table[b"stsz"]
    version, fixed, n = struct.unpack_from(">III", buf)
    require(not version and 0 < n <= 100000 and len(buf) == 12+(0 if fixed else 4*n),
            "Sample size table")
    sizes = [fixed]*n if fixed else struct.unpack_from(f">{n}I", buf, 12)
    chunks = entries(table[b"stco"], ">I")
    runs = entries(table[b"stsc"], ">III")
    require(runs[0][0] == 1 and runs[-1][0] <= len(chunks), "Chunk range")
    ranges = []
    for (first, k, desc), (stop, _, _) in zip(runs, runs[1:]+[(len(chunks)+1, 0, 0)]):
        require(desc == 1 and first < stop and 0 < k <= n, "Chunk run")
        for (pos,) in chunks[first-1:stop-1]:
            for _ in range(k):
                require(len(ranges) < n, "Excess samples")
                size = sizes[len(ranges)]
                require(0 < size <= 2**22 and bounds[0] <= pos <= bounds[1]-size, "Sample range")
                ranges.append((pos, pos+size))
                pos += size
    require(len(ranges) == n, "Missing samples")
    ordered = sorted(ranges)
    require(all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:])), "Overlapping samples")
    return ranges


def metadata(buf):
    atoms = dict(boxes(buf))
    keys = [v.removeprefix(b"com.apple.quicktime.").decode()
            for _, v in boxes(atoms[b"keys"][8:])]
    values = {keys[int.from_bytes(k, "big")-1]: dict(boxes(v))[b"data"][8:]
              for k, v in boxes(atoms[b"ilst"])}
    require(len(keys) == len(values), "Metadata key count")
    return values


def segment(desc, f, ranges):
    keys = dict(boxes(desc[24:]))[b"keys"]
    (index, entry), = boxes(keys)
    fields = dict(boxes(entry))
    require(fields[b"keyd"] == b"mdtacom.apple.quicktime.segment-identifier"
            and fields[b"dtyp"][4:] == b"com.apple.quicktime.uuid", "Unknown timed metadata")
    for start, end in ranges:
        f.seek(start)
        (key, payload), = boxes(f.read(end-start))
        require(key == index and len(payload) == 36, "Unexpected metadata sample")
    return "segment-identifier", sum(b-a for a, b in ranges)


def inventory(path, ident, monitor, original):
    """Return only approved device fields and structural summaries, never raw tags."""
    movie = list(boxes(moov(path)))
    tags = metadata(dict(movie)[b"meta"])
    require(set(tags) == {"full-frame-rate-playback-intent", "make", "model", "software",
                          "creationdate"} and tags["make"] == b"Apple"
            and tags["model"] == b"iPhone 14 Pro", "Unexpected device metadata")
    scale, span = header(dict(movie)[b"mvhd"])
    tracks = []
    video = None
    with path.open("rb") as f:
        bounds = data_range(f)
        for tag, buf in movie:
            if tag != b"trak":
                continue
            track = dict(boxes(buf))
            media = dict(boxes(track[b"mdia"]))
            units, ticks = header(media[b"mdhd"])
            kind = media[b"hdlr"][8:12].decode()
            table = dict(boxes(dict(boxes(media[b"minf"]))[b"stbl"]))
            desc = table[b"stsd"]
            require(desc[:8] == struct.pack(">II", 0, 1), "Description count")
            codec = desc[12:16].decode()
            require({"vide": "hvc1", "soun": "mp4a", "meta": "mebx"}[kind] == codec,
                    "Unexpected track")
            ranges = sample_ranges(table, bounds)
            n = len(ranges)
            dts, ct, offsets = clocks(table[b"stts"], table.get(b"ctts"), n, ticks)
            (duration, start, rate), = entries(dict(boxes(track[b"edts"]))[b"elst"], ">Iii")
            require(rate == 65536, "Unsupported edit rate")
            row = dict(id=ident, track=kind, codec=codec, samples=n, media_scale=units,
                       media_ticks=ticks, movie_scale=scale, movie_ticks=span, edits=1,
                       edit_ticks_movie=duration, start_ticks_media=start, rate=rate/65536,
                       stts_runs=int.from_bytes(table[b"stts"][4:8], "big"),
                       ctts_runs=int.from_bytes(table.get(b"ctts", b"")[4:8], "big"),
                       metadata_key=None, metadata_bytes=None)
            tracks.append(row)
            if kind == "meta":
                row["metadata_key"], row["metadata_bytes"] = segment(desc, f, ranges)
            if kind != "vide":
                continue
            require(start == 0 and duration <= span and max(ct)*scale < duration*units
                    and units == 2400,
                    "Video edit does not cover all samples")
            cslg = struct.unpack(">Iiiiii", table[b"cslg"])
            require(cslg == (0, -min(offsets), min(offsets), max(offsets), 0, ticks), "cslg")
            props = dict(id=ident, model=tags["model"].decode(),
                         playback_intent=int.from_bytes(tags["full-frame-rate-playback-intent"], "big"),
                         movie_s=span/scale, media_ticks=ticks, timescale=units, samples=n,
                         sample_rate_file=n*units/ticks, edits=1, start_tick=start, rate=rate/65536,
                         movie_ticks=span, movie_scale=scale, video_edit_ticks_movie=duration,
                         tail_ticks=ticks-duration*units/scale, cslg_shift=cslg[1],
                         offset_min=min(offsets), offset_max=max(offsets),
                         nonzero_offsets=sum(x != 0 for x in offsets),
                         reordered=sum(a != b for a, b in zip(ct, sorted(ct), strict=True)),
                         width=struct.unpack_from(">H", desc, 40)[0],
                         height=struct.unpack_from(">H", desc, 42)[0])
            packet = None
            if original:
                camera = metadata(track[b"meta"])
                require(set(camera) == {"camera.lens_model", "camera.focal_length.35mm_equivalent",
                                        "camera.lens_irisfnumber", "apple-maker-note.74",
                                        "apple-maker-note.97"}, "Unexpected camera metadata")
                require(camera["camera.lens_model"] == b"iPhone 14 Pro back camera 6.86mm f/1.78"
                        and camera["camera.lens_irisfnumber"] == b"F1.78", "Lens metadata")
                props.update(lens=camera["camera.lens_model"].decode(),
                             focal_equiv_mm=int(camera["camera.focal_length.35mm_equivalent"]),
                             note74_bytes=len(camera["apple-maker-note.74"]),
                             note97_bytes=len(camera["apple-maker-note.97"]))
                require(desc[-4:] == bytes(4), "Sample description terminator")
                hvcc = dict(boxes(desc[94:-4]))[b"hvcC"]
                nal, sei = Counter(), Counter()
                length, config = configuration(hvcc, sei)
                for i, (a, b) in enumerate(ranges):
                    monitor.record(ident)
                    f.seek(a)
                    data = f.read(b-a)
                    require(len(data) == b-a, "Incomplete video sample")
                    nal.update(nal_types(data, length, sei))
                packet = dict(samples=n, bytes=sum(b-a for a, b in ranges), length_bytes=length,
                              types=dict(nal), hvcC=dict(config), sei_payload_types=dict(sei),
                              prefix=nal[39]+config[39], suffix=nal[40]+config[40])
            video = props, dts, ct, packet
    require(sorted(row["track"] for row in tracks) == ["meta", "soun", "vide"], "Track set")
    return video, tracks, tags["creationdate"]
