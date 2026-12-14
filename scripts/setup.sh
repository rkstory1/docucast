#!/bin/zsh
# docucast setup, the same on every Mac:
#   setup.sh check            what is there and what is missing
#   setup.sh install          once per Mac (safe to run again): ffmpeg and node via Homebrew, the Remotion kit in
#                             ~/.docucast/kit, the Python tools in ~/.docucast/venv, Remotion's browser
#   setup.sh install-demucs   optional (about 1 GB): the voice/music splitter for the audiomeasure.py check
#   setup.sh new NNN-slug     a video folder with the px kit, the sound engine, the generated effects and music, and starter shots
# Everything the skill needs lives in the skill (kit code, fonts, effects, scripts) or in ~/.docucast (installed
# from pinned versions), so nothing depends on one machine. Video folders go in $DOCUCAST_VIDEOS
# (default ~/docucast-videos).
SELF=${0:A}; S=${0:A:h:h}; H=~/.docucast; KIT=$H/kit; PY=$H/venv/bin/python
V=${DOCUCAST_VIDEOS:-~/docucast-videos}
ok() { print -P "%F{green}ok%f   $1" }; warn() { print -P "%F{yellow}warn%f $1" }; bad=0; miss() { warn "$1"; bad=1 }

check() {
  command -v ffmpeg >/dev/null && ok "ffmpeg" || miss "ffmpeg missing"
  command -v node >/dev/null && ok "node $(node --version)" || miss "node missing"
  [[ -d $KIT/node_modules/remotion && -d $KIT/node_modules/@remotion/fonts ]] && ok "Remotion kit $(node -p "require('$KIT/node_modules/remotion/package.json').version" 2>/dev/null) in $KIT" || miss "no Remotion kit in $KIT"
  [[ -x $PY ]] && $PY -c "import numpy, cv2, faster_whisper, soundfile, PIL" 2>/dev/null && ok "Python tools in $H/venv (numpy, opencv, faster-whisper, soundfile, Pillow)" || miss "no Python tools in $H/venv"
  [[ -x $H/bin/mask && -x $H/bin/faces && -x $H/bin/ocr && -x $H/bin/facepos ]] && ok "Vision tools (mask, faces, ocr, facepos) in $H/bin" || miss "Vision tools missing in $H/bin (layers.py, look.py, next.sh and the framing check need them)"
  [[ -x $H/demucs/bin/python ]] && ok "demucs (optional, for audiomeasure.py)" || warn "demucs not installed (optional): setup.sh install-demucs"
  [[ -f $S/scripts/sfx.py && -f $S/scripts/music.py ]] && ok "sound is made on this Mac (sfx.py, music.py): no sound files to download" || miss "sfx.py or music.py missing in $S/scripts"
  [[ $(ls $S/templates/remotion/public/fonts/*.woff2 2>/dev/null | wc -l) -ge 5 ]] && ok "fonts (Almarai, Geist)" || miss "fonts missing in $S/templates/remotion/public/fonts"
  ok "videos go in $V"
  (( bad )) && print "run:  $SELF install" || true
}

install() {
  if ! command -v ffmpeg >/dev/null || ! command -v node >/dev/null; then
    command -v brew >/dev/null || { warn "Homebrew is needed first: https://brew.sh"; return 1; }
    command -v ffmpeg >/dev/null || brew install ffmpeg
    command -v node >/dev/null || brew install node
  fi
  mkdir -p $KIT
  cp $S/templates/remotion/package.json $KIT/package.json
  (cd $KIT && npm install --no-audit --no-fund --loglevel=error) || { warn "npm install failed"; return 1; }
  (cd $KIT && npx --no-install remotion browser ensure >/dev/null 2>&1) && ok "Remotion browser ready" || warn "Remotion will fetch its browser on the first render"
  [[ -x $PY ]] || python3 -m venv $H/venv
  $PY -m pip -q install --upgrade pip
  $PY -m pip -q install numpy opencv-python-headless faster-whisper soundfile pillow || { warn "pip install failed"; return 1; }
  mkdir -p $V $H/bin
  for t in mask faces ocr facepos; do swiftc -O $S/scripts/$t.swift -o $H/bin/$t 2>/dev/null || warn "could not build $t: run xcode-select --install, then this again"; done
  check
}

install_demucs() {
  [[ -x $H/demucs/bin/python ]] || python3 -m venv $H/demucs
  $H/demucs/bin/python -m pip -q install demucs soundfile && ok "demucs in $H/demucs"
}

new() {
  local slug=$1 D=$V/$1
  [[ $slug =~ '^[0-9]{3}-[a-z0-9-]+$' ]] || { warn "name it NNN-short-slug with the next free number in $V"; return 1; }
  [[ -e $D && -d $D && -z "$(ls -A $D | grep -vE '\.(log|md|txt)$')" ]] || { [[ ! -e $D ]] || { warn "$D already exists and holds more than a log or notes"; return 1; }; }
  [[ -d $KIT/node_modules/remotion && -x $PY ]] || { warn "not installed on this Mac yet: $SELF install"; return 1; }
  mkdir -p $D/{voice/raw,voice/orig,music,sfx,art-src,research,out/thumbs,archive} $D/remotion/{out/sheets,public/art,public/px}
  rsync -a $S/templates/remotion/ $D/remotion/
  ln -s $KIT/node_modules $D/remotion/node_modules
  printf '#!/bin/sh\nexec "$HOME/.docucast/venv/bin/python" "$@"\n' > $D/py   # ./py = the skill's Python on every Mac (a symlink loses the venv)
  cp $S/scripts/{script2tts.py,pace.sh,transcribe.py,align.py,timeline.py,sound.py,mix.py,sfxinfo.py,srt.py,flicker.py,motion.py,audiomeasure.py,qc-events.py,overlap.py,fetch-voice.py,finish.sh,import-art.sh,layers.py,edge.py,look.py,strip.py,plan.py,film.py,ed.py} $D/
  cp $S/scripts/{runner.min.js,runner.js,sheet.py,prompts.py,placeholders.py,batches.py,contact.py,next.sh,waitfor.sh} $D/art-src/; mkdir -p $D/art-src/b
  cp $S/scripts/{sfx.py,music.py,crop.py} $D/
  (cd $D && $PY sfx.py sfx >/dev/null && $PY sfxinfo.py >/dev/null 2>&1) || warn "could not make the effects: run ./py sfx.py sfx"
  (cd $D && $PY music.py music 120 >/dev/null) && ok "made $(ls $D/sfx | wc -l | tr -d ' ') effects and 3 music beds from code (no downloads)" || warn "could not make the music beds: run ./py music.py music 120"
  chmod +x $D/*.sh $D/art-src/*.sh $D/py $D/remotion/*.sh
  : > $D/remotion/public/art/.placeholders
  cp $S/templates/project/{brief.md,script.md,upload.md} $D/ 2>/dev/null
  ok "created $D (composition Video, files will be named docucast-${slug%%-*}-*.mp4)."
  warn "timeline.py (BREATH), srt.py (NUM), mix.py (music) and art-src/batches.py (faces) hold example lists: rewrite them for this story. The shots go in film.py, run by plan.py (it replaces the two starter specs in remotion/src/shots.tsx); a whole film to copy is $S/references/example-film."
  print "next: brief.md (pitch, facts), script.md, then voice. Test the kit now:  cd $D/remotion && node dump-shots.mjs && ./at.sh test 2 1 4.5"
}

case ${1:-check} in
  check) check ;;
  install) install ;;
  install-demucs) install_demucs ;;
  new) new ${2:?usage: setup.sh new NNN-slug} ;;
  *) print "usage: setup.sh check | install | install-demucs | new NNN-slug" ;;
esac
