## SignalDesk v6.0.0

A single-user Python prototype for reviewing sales hiring evidence and previewing changes to an Attio company record.

### What you can try

- Group Greenhouse sales postings, check their publication dates and compare hiring activity across boards.
- Review the evidence, approve or reject a recommendation and revisit the decision history.
- Prepare a prompt for manual AI research, save reviewed briefs separately and print individual reports.
- Compare three proposed CRM fields with simulated values. Repeat the same update to see duplicate prevention.

### Run the offline demo

Extract the source into a new folder. With Python 3.11 or later, run these commands from that folder.

```powershell
python -m unittest -v
python demo.py
python signaldesk_v6.py
```

In Hiring review, select Fablepeak. Three of four groups qualify and the hiring score is 35/35. Follow the README to simulate an update.

### Validation and limits

Four offline tests passed. Live Attio validation is pending. Simulation is the default. The hiring score describes recruitment activity only. Keep the local SQLite database private because it stores research and decisions in plain text.
