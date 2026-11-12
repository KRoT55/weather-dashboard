# weather-dashboard — issues

Open problems for this project only. Status: `open` · `blocked` · `done`.

| # | Status | Problem | Next action |
|---|---|---|---|
| 1 | blocked | Never run on real data: Claude's sandbox can't reach api.open-meteo.com. README results block is still empty. | Run `python -m weather_dashboard --city Kyiv --compare Kyiv Lviv Odesa` on the PC (or allow the Open-Meteo domains in Claude settings) and check the charts. |
| 2 | open | `.github/workflows/tests.yml` couldn't be written to disk by the remote tools (protected path). | Create the file manually or via git when the repo is pushed. |
| 3 | open | CI and Streamlit Cloud need `pstyle` from GitHub; `KRoT55/pstyle` doesn't exist yet. | Publish `_brand` as public repo `KRoT55/pstyle`. |
| 4 | open | No live demo link. | Deploy to Streamlit Community Cloud after #3. |
| 5 | open | Weather-code → text mapping is English only and coarse. | Optional: emoji icons per code in the dashboard table. |
| 6 | done | Dec 31 ↔ Jan 1 window bug (New Year week lost half its history). | Fixed with circular distance, covered by tests. |
