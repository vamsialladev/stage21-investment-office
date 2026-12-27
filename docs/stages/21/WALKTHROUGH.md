# Offline walkthrough

The group is fictional, the data is synthetic and all 50 proposals are made up. Everything runs on your computer with Python 3.11 or newer. It needs no internet, account or key.

You will cut the money by 30%, find out why the third best proposal loses, try to save it, and hear the appeal. Allow about ten minutes.

## Start

From the repository folder. The first command rebuilds what the earlier stages published, and stops before anybody has recommended anything.

```powershell
python -m meridian demo --fresh
```

```powershell
python -m meridian serve
```

When a step names a person, open http://localhost:8023/investment, pick them under **Viewing as** and press **Switch**. Then open the address in the step. The first time, the page
says **You cannot open this**. The menu is there all the same. After each button, press **Show the updated page**.

## 1. Read the ranking (1 minute)

As **Chief AI Officer**, open http://localhost:8023/investment. With $50,000,000, 37 of 50 proposals get money. The last column says why for each.

## 2. Cut the money (2 minutes)

Open http://localhost:8023/investment/cut. Leave 35000000 in the form and press **Rank and fund again**. Seven proposals lose their money. **Group forecasting** is number 3 and loses, because it
needs the data platform, which is number 35. The page also says what the rule costs: with those two first, the value over five years would be $3,445,633 higher, and with the best list by value $6,414,731.

## 3. Recommend it (1 minute)

Write a reason and press **Recommend**. Open http://localhost:8023/investment/case/CASE-210001. You see no button, because somebody else must decide.

## 4. Try to save number 3 (2 minutes)

As **Investment committee chair**, open the same case. Under **Change one proposal** choose **P-06**, **Fund it first**, a date in 2027 and a reason, and press **Make a new version**. The app refuses: it needs P-07.

## 5. Decide (1 minute)

Write what you checked and press **Approve**.

## 6. The division appeals (2 minutes)

As **Supply planning lead**, open http://localhost:8023/investment/mine. You see only the proposals of your division. Choose **P-06**, say what the committee missed and press **Send**. As **Board chair**, open
http://localhost:8023/investment/case/CASE-210001 and answer.

## 7. Time is not cash (2 minutes)

As **Benefits reviewer**, open http://localhost:8023/investment/pilot. The hotel assistant frees 440,000 hours, and the first year still loses 44%. Choose quarter 1, write "No invoice yet" and press
**Record the review**. Expansion stops.

![The cut: 37 proposals before, 30 after. Group forecasting is number 3 on the list and still loses.](screenshots/cut.png)

## Reset

Press Ctrl+C, then run `python -m meridian reset` and `python -m meridian demo`. That plays the whole story and gives the same files each time. For the stress cases (return below the plan,
funding cut, people do not use it), run `python -m meridian scenarios`.

## If something goes wrong

| You see | Do this |
|---|---|
| "Stage 21 has already run on this database" | Run `python -m meridian demo --fresh` again |
| "stand-in (SIMULATED ONLY)" on the ranking | Stage 27's file is missing or damaged. Run `python -m meridian reset` and `python -m meridian demo` |
| "You cannot open this" | Switch to the person named in the step |
| The port is in use | Add `--port 8030` to `serve`, and use that number in the address |
