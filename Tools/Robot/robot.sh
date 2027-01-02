#!/bin/bash
# The play robot: plays the game by itself in a copy of the project, photographs every screen and checks the texts.
#
#   Tools/Robot/robot.sh [en|ko] [plan] [name]
#
#   plan   "all" (the default), or parts with commas between them:
#            home          the title, Choose a day, Case Files, Settings, Credits, as a new player sees them
#            files         the same with every day open
#            2             every case of Day 2, the verdicts taking turns
#            2:brother_scam:red   one case (the variant's id) and its verdict: gold sends the money, red hangs up
#                          (":quick" at the end skips the tour of every panel and app)
#            papers        the paper after every case and verdict: the next morning, and on the desk the day after
#            things:2      everything Jiwoo has words for in Day 2's room, and every line about it
#            pauses        the pause menu in a day, in Training and in the Story: its questions, a new language, the way out
#            training      the eight calls
#            story:scam, story:real   the chapter, with either loan call (":others" at the end gives the other answers)
#            story2:motel  chapter 2 by one of its ways: motel, poster, five, late, boy (Doyun goes to the motel),
#                          search, lost, held (his mother does); "story2" alone plays them all
#            story3:trust  chapter 3 likewise: trust, app, wall, debt, police, take; "story3" alone plays them all
#            story4:warm   chapter 4 likewise: warm, script, truth, boy, right; "story4" alone plays them all
#            story5:quiet  chapter 5 likewise: quiet, same, home, empty, lane; "story5" alone plays them all
#            story6:table  chapter 6 likewise: table, signed, fine, taemin, line, nobody, stop, asks, late, given, free; "story6" alone plays them all
#            film:day, film:rain, film:video, film:training, film:story, film:title   films that scene with a moving mouse and the
#                          game's own sound (".mp4", a ".wav", and a ".txt" of what happens when); ":music" keeps the music
#            film:night    the Story's night only, with Arin told about the day (":sensed": she comes by herself, ":alone": nobody does)
#            film:morning  the Story's kitchen and plant, up to the break room (film:morning2: chapter 2's kitchen)
#            film:motel    chapter 2's room 304, from the lift to the boy at the door
#            film:voice    chapter 3's call in Siwoo's voice and the face that comes with it (film:locker: the station and locker 17)
#            film:floor    chapter 4's lane, the call floor and the first card
#            store         the title's room and the phone by themselves, for the store page's cover (store.py)
#            monkey:title, monkey:2, monkey:training, monkey:story, monkey:story2 to monkey:story6   clicks, drags and keys at random, for errors nobody would look for;
#                          monkey:2:300:7 is 300 seconds and another throw of the dice
#   name   the run's folder under Builds/Robot, and its copy of the project (default: the language)
#   SIZE=1440x900 in front plays in a window of that size (1920x1080 without it); FPS=60 films at 60 frames a second (30)
#
# Unity runs without a window in an APFS copy of the project (it takes no room until something changes) that is called
# "DCM Robot <name>", so its saves are its own and an open editor is left alone. Two robots can run side by side under
# two names. The pictures and report.txt land in Builds/Robot/<name>; look at them with sheet.py.
# report.txt lists errors the game logged, buttons and screens that never came, and texts that are cut off (CUT, NO ROOM),
# off the screen (OFF), spilling out of their frame (SPILLS) or missing a letter (NO LETTER), whose letters are drawn
# outside their box (DRAWN) or whose words are torn apart at the end of a line (TORN), marks of a case that no click
# could circle (NOT CIRCLED), a pen's ring that the edge of its page cuts off (RING CUT), a notebook that does not lead
# on to the next claim (NOT LED ON), the tutorial's arrow (NO ARROW, ARROW LOST), a hurried morning with something missing
# (NOT WHOLE), a button that does not say it has saved the file (NOT SAVED), a line somebody says without a sound (NO VOICE), and something Jiwoo has words for that is not
# in the room, or that the pointer finds from nowhere (NO THING, HIDDEN THING). lines.txt has every text of more than one line as it was broken.
# Everything is in one function: bash reads it whole before it starts, so editing this file never disturbs a running robot.
main() {
set -euo pipefail
lang=${1:-en}; plan=${2:-all}; name=${3:-$lang}
repo=$(cd "$(dirname "$0")/../.." && pwd)
out=$repo/Builds/Robot/$name
copy=$repo/Builds/Robot/.copies/$name
unity=${UNITY:-/Applications/Unity/Hub/Editor/$(sed -n 's/^m_EditorVersion: //p' "$repo/ProjectSettings/ProjectVersion.txt")/Unity.app/Contents/MacOS/Unity}

[ "$plan" = all ] && plan=home,0,1,2,3,4,training,story:scam,story:real,story2,story3,story4,story5,story6,pauses,files
# "story2" to "story6" by themselves: every way through them.
plan=$(sed -E 's/(^|,)story2(,|$)/\1story2:motel,story2:poster,story2:five,story2:late,story2:boy,story2:search,story2:lost,story2:held\2/' <<< "$plan")
plan=$(sed -E 's/(^|,)story3(,|$)/\1story3:trust,story3:app,story3:wall,story3:debt,story3:police,story3:take\2/' <<< "$plan")
plan=$(sed -E 's/(^|,)story4(,|$)/\1story4:warm,story4:script,story4:truth,story4:boy,story4:right\2/' <<< "$plan")
plan=$(sed -E 's/(^|,)story5(,|$)/\1story5:quiet,story5:same,story5:home,story5:empty,story5:lane\2/' <<< "$plan")
plan=$(sed -E 's/(^|,)story6(,|$)/\1story6:table,story6:signed,story6:fine,story6:taemin,story6:line,story6:nobody,story6:stop,story6:asks,story6:late,story6:given,story6:free\2/' <<< "$plan")

# Two copies that open at the same moment can leave one of them without its scripts: they open one after the other.
door=$repo/Builds/Robot/.copies/.opening
through() { [ "$(cat "$door/who" 2>/dev/null)" != "$name" ] || rm -rf "$door"; }
mkdir -p "$copy"
until mkdir "$door" 2>/dev/null; do
  # A robot that was stopped in the middle of opening leaves the door shut.
  if [ -n "$(find "$door" -maxdepth 0 -mmin +3 2>/dev/null)" ]; then rm -rf "$door"; else sleep 2; fi
done
echo "$name" > "$door/who"
trap through EXIT
for d in Library Assets Packages ProjectSettings; do
  if [ ! -d "$copy/$d" ]; then
    cp -Rc "$repo/$d" "$copy/$d"
  elif [ $d != Library ]; then
    rsync -a --delete "$repo/$d/" "$copy/$d/"
  fi
done
sed -i '' "s/^  productName: .*/  productName: DCM Robot $name/" "$copy/ProjectSettings/ProjectSettings.asset"

rm -rf "$out"; mkdir -p "$out"
start=$SECONDS
status=0
( until grep -q "StopAssetImportingV2" "$out/unity.log" 2>/dev/null || [ $((SECONDS - start)) -gt 150 ]; do sleep 1; done
  through ) &
"$unity" -batchmode -projectPath "$copy" -executeMethod DontCallMe.Editor.Tools.PlayRobotStart.Go \
  -robotOut "$out" -robotLang "$lang" -robotPlan "$plan" -robotSize "${SIZE:-1920x1080}" \
  -robotFps "${FPS:-30}" -robotFfmpeg "$(command -v ffmpeg || echo ffmpeg)" -logFile "$out/unity.log" || status=$?
# The robot's saves, its logs and the week's picture were its own; nobody needs them now.
company=$(sed -n 's/^  companyName: //p' "$copy/ProjectSettings/ProjectSettings.asset")
saves="unity.$company.DCM Robot $name"
defaults delete "$saves" > /dev/null 2>&1 || true
rm -f "$HOME/Library/Preferences/$saves.plist"
rm -rf "$HOME/Library/Application Support/$company/DCM Robot $name"
echo "robot $name: exit $status after $((SECONDS - start)) s, $(ls "$out" | grep -c '\.jpg$' || true) pictures in $out"
grep -E "error CS|\[PlayRobot\]" "$out/unity.log" | sort -u | head -5 || true
# A copy several days behind the project can come up without its scripts: nothing in the game answers then.
grep -q "The referenced script on this Behaviour" "$out/unity.log" && echo "this copy lost its scripts: delete $copy and run again" || true
[ -f "$out/report.txt" ] && cat "$out/report.txt" || echo "no report: see $out/unity.log"
}
main "$@"; exit
