# Voice script for the Mirpur game (Eleven v4, Bangla)

Every character is recorded. To record one again, take its name out of DONE in tools/voice/script.mjs and run it.

1. Pick **Eleven v4**, language **Bengali**, and a voice that fits the description. Low stability (more expressive) suits these.
2. Copy the whole block, generate it, and save the audio with the name above the block, for example `03_cng_driver.mp3`.
3. Leave every `[long pause]` in. That silence is where the lines get cut apart. Keep the lines in this order.
4. If a tag such as `[angry]` is spoken aloud, delete that tag and generate again. If a word sounds wrong, change the spelling freely.

Put the finished files in `mirpur-city/assets/voice/raw/`. More than one take is welcome: `03_cng_driver_b.mp3`.
