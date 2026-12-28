# DSML-F17-B

**What I built.** One clean row for each sale entry, with the units from the counter and the app and a mark for offer days.

**How I checked that an offer never doubled an entry.** I made one row for each product and offer day and removed double days. The join stops with an error if a day matches twice, and the number of entries is the same before and after.
