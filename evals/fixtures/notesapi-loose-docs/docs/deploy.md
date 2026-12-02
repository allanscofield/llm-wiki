# Deploying

We deploy on a single VM with systemd. Unit file lives at /etc/systemd/system/notesapi.service.
Database file sits next to the app as notes.sqlite3 — remember it is NOT backed up automatically.

Steps: git pull, pip install -e ., systemctl restart notesapi.
