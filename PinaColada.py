from earsketch import *

# slowed version is about 86.4 bpm (97 x 0.8909)
setTempo(86.4)

# slowed the song down in colab first, then cut into ~28s pieces
# bc earsketch won't let me upload anything over 30s
parts = [
    LEXIDASFDSFWEFDC_SLOW_00,
    LEXIDASFDSFWEFDC_SLOW_01,
    LEXIDASFDSFWEFDC_SLOW_02,
    LEXIDASFDSFWEFDC_SLOW_03,
    LEXIDASFDSFWEFDC_SLOW_04,
    LEXIDASFDSFWEFDC_SLOW_05,
    LEXIDASFDSFWEFDC_SLOW_06,
    LEXIDASFDSFWEFDC_SLOW_07,
    LEXIDASFDSFWEFDC_SLOW_08,
    LEXIDASFDSFWEFDC_SLOW_09,
    LEXIDASFDSFWEFDC_SLOW_10,
]

# earsketch works in bars not seconds
# 1 bar = 4 beats, 1 min = 60 sec, so bars per sec = bpm / (4 x 60) = bpm / 240
bars_per_sec = 86.4 / 240
piece_bars = 28 * bars_per_sec     # one 28s piece in bars (about 10)

# the remix has to be under 2 min, so i only keep these sections and skip the repeats
# [start bar, end bar] in the full slowed song, found by listening
intro = [1, 10]           # before the vocals come in
chorus = [49.6, 72.6]     # kiss of life -> "sky is full of love"
outro = [89.8, 98]        # "you wrapped me up in the color of love"
sections = [intro, chorus, outro]

# cuts one section out of the song
# a section can cross from one 28s piece into the next, so it grabs a bit from each
# returns a list of [slice, length in bars]
def get_section(src_start, src_end):
    bits = []
    cur = src_start
    while cur < src_end - 0.01:
        # which piece this point is in (+0.001 stops tiny decimal errors at the joins)
        idx = int((cur - 1) / piece_bars + 0.001)
        piece_start = 1 + idx * piece_bars
        piece_end = piece_start + piece_bars
        # if the section ends inside this piece, stop there, otherwise stop at the end of the piece
        if src_end < piece_end:
            stop = src_end
        else:
            stop = piece_end
        # safety: if it didn't move forward, stop so the page doesn't freeze
        if stop - cur < 0.01:
            break
        # createAudioSlice(sound, start bar, end bar) - bars counted from the start of that piece
        slice_end = 1 + stop - piece_start
        # don't go past the end of the piece (tiny decimal errors can push it over)
        if slice_end > piece_bars + 0.98:
            slice_end = piece_bars + 0.98
        slice_start = 1 + cur - piece_start
        # don't start before the beginning of the piece either
        if slice_start < 1:
            slice_start = 1
        sl = createAudioSlice(parts[idx], slice_start, slice_end)
        bits.append([sl, stop - cur])
        cur = stop
    return bits

# puts the bits on track 1 one after another, starting at bar pos
# returns the bar where it ends, so the next section can start there
def place(bits, pos):
    for b in bits:
        # fitMedia(sound, track, start bar, end bar)
        fitMedia(b[0], 1, pos, pos + b[1])
        pos = pos + b[1]
    return pos

# put the 3 sections back to back and remember where each one starts
pos = 1
starts = []
for s in sections:
    starts.append(pos)
    pos = place(get_section(s[0], s[1]), pos)
song_end = pos

chorus_in = starts[1]
outro_in = starts[2]

# setEffect(track, effect, setting, value) = same value the whole time
# setEffect(track, effect, setting, start value, start bar, end value, end bar)
#   = value changes smoothly between those bars

# far to near intro: filter 400 -> 5000 Hz, volume -20 -> 0 dB
setEffect(1, FILTER, FILTER_FREQ, 400, 1, 5000, chorus_in)
setEffect(1, VOLUME, GAIN, -20, 1, 0, chorus_in)

# reverb for the wet / dreamy feel, 2.5 sec long
# mix = how much effect (0 = none, 1 = full), wet in the intro then drops to 0.3
setEffect(1, REVERB, REVERB_TIME, 2500)
setEffect(1, REVERB, MIX, 0.9, 1, 0.3, chorus_in)

# ending floats away (opposite of the intro)
fade_start = outro_in + 3
setEffect(1, FILTER, FILTER_FREQ, 5000, fade_start, 400, song_end)
setEffect(1, VOLUME, GAIN, 0, fade_start, -30, song_end)
setEffect(1, REVERB, MIX, 0.3, fade_start, 0.9, song_end)

# chorus = wobbly floaty sound
setEffect(1, CHORUS, MIX, 0.4)

# quiet echo every 0.5 sec
setEffect(1, DELAY, DELAY_TIME, 500)
setEffect(1, DELAY, MIX, 0.15)
# old tape / speaker tone - less highs, a bit warmer lows, no hiss
setEffect(1, EQ3BAND, EQ3BAND_HIGHGAIN, -6)
setEffect(1, EQ3BAND, EQ3BAND_LOWGAIN, 2)

# pad layer made in garageband, on track 2
# comes in with the chorus, helps smooth the jump from the intro
pad = LEXIDASFDSFWEFDC__PAD2
fitMedia(pad, 2, chorus_in, song_end)

# keep the pad quiet and soft so it sits behind the song
setEffect(2, VOLUME, GAIN, -40, chorus_in, -28, chorus_in + 4)   # fades up from very quiet
setEffect(2, VOLUME, GAIN, -28, fade_start, -45, song_end)       # fades out with the song
setEffect(2, REVERB, REVERB_TIME, 3000)
setEffect(2, REVERB, MIX, 0.9)
setEffect(2, FILTER, FILTER_FREQ, 700)         # cuts the highs so it blends in