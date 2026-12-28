# Data

**Comments.** All 447 comments posted to docket [HHS-ONC-2026-0001](https://www.regulations.gov/docket/HHS-ONC-2026-0001) between January 8 and February 25, 2026. They are public records.

`src/corpus.py` downloads the text from [24rahul/HHS-RFI](https://github.com/24rahul/HHS-RFI), a public repo that stores what the official regulations.gov API returned, attachments included. The download is pinned to one commit so the numbers here don't shift. That project ran its own study of the same docket, on where groups stand on oversight, liability and regulation. I used only the official text fields and none of its codes.

As a check, I compared 43 of the comments with a second public copy ([andres-gov/ai_lab](https://github.com/andres-gov/ai_lab)). Organization names matched in all 43, and the two texts shared at least 93% of their words in every case.

The full text isn't stored in this repo, because some comments come from private individuals. The output tables link to each comment on regulations.gov, and individuals show up as "no organization listed."

**birth_passages_coded.csv.** A first reading, done with Claude, of each comment that mentions pregnancy, birth or newborns. The level column says how central birth is to the comment:

- main topic: the comment is about pregnancy or birth
- point: birth is part of a point the comment makes about AI or health data
- passing: birth shows up in a citation, a job title, a list or a side remark
