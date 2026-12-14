"""Read the four known QuickTime headers only. Reject unsupported layouts."""
import struct


def boxes(buf):
    start = 0
    while start < len(buf):
        size, tag = struct.unpack_from(">I4s", buf, start)
        if not 8 <= size <= len(buf)-start:
            raise ValueError("Unexpected MOV box size")
        yield tag, buf[start+8:start+size]
        start += size


def moov(path):
    with path.open("rb") as f:
        while True:
            size, tag = struct.unpack(">I4s", f.read(8))
            if size < 8:
                raise ValueError("Unexpected MOV header")
            if tag == b"moov":
                if size > 2**22:
                    raise ValueError("Unexpected movie header size")
                return f.read(size-8)
            f.seek(size-8, 1)


def header(buf):
    if buf[0] != 0:
        raise ValueError("Only version zero is expected")
    return struct.unpack_from(">II", buf, 12)


def describe(path):
    movie = list(boxes(moov(path)))
    timescale, duration = header(dict(movie)[b"mvhd"])
    tags = dict(boxes(dict(movie)[b"meta"]))
    keys = [v for _, v in boxes(tags[b"keys"][8:])]
    values = {keys[int.from_bytes(k, "big")-1]: dict(boxes(v))[b"data"][8:]
              for k, v in boxes(tags[b"ilst"])}
    tracks = []
    for key, data in movie:
        if key != b"trak":
            continue
        track = dict(boxes(data))
        media = dict(boxes(track[b"mdia"]))
        if media[b"hdlr"][8:12] == b"vide":
            tracks.append((track, media))
    (track, media), = tracks
    scale, ticks = header(media[b"mdhd"])
    stbl = dict(boxes(dict(boxes(media[b"minf"]))[b"stbl"]))
    count = struct.unpack_from(">I", stbl[b"stsz"], 8)[0]
    edit = dict(boxes(track[b"edts"]))[b"elst"]
    version, entries, span, offset, rate = struct.unpack(">IIIii", edit)
    if version or entries != 1 or span != duration:
        raise ValueError("Unexpected edit list")
    return dict(model=values[b"com.apple.quicktime.model"].decode(),
                playback_intent=int.from_bytes(values[b"com.apple.quicktime.full-frame-rate-playback-intent"], "big"),
                movie_s=duration/timescale, media_ticks=ticks, timescale=scale,
                samples=count, sample_rate_file=count*scale/ticks, edits=entries,
                start_tick=offset, rate=rate/65536), values[b"com.apple.quicktime.creationdate"]
