[![make.fun](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/muhammadaldy198/atlas-tilt-7453/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/muhammadaldy198/atlas-tilt-7453/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
Bounty: https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7

# Atlas Tilt

A tiny flour-dusted kitchen robot hoists a hilariously lopsided sourdough
overhead like Atlas: the right flank droops past its hands, stretch cracks
opening, steam curling off the opened score. One eye squints with pride,
the other glows up at the loaf; a flour handprint marks its cheek and the
tipped flour sack spills across the counter. Deep teal kitchen, warm
window light, one clear focal joke that reads at thumbnail size.

Pure-stdlib SDF painter (`main.py`, no third-party imports). Run:

    MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py

Writes a deterministic 1024x1024 `entry.png` (about 540 KB) in roughly
10 seconds, inside the 60-second grader budget. The gate tests run the
program twice grader-style and compare bytes:
`python3 -m unittest test_entry -v`.
