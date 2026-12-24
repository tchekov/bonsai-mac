Hi, can you do the yearly clean-up of our sightings database?

The tablet in the north hide downloads the whole of `current.db` every morning over a very poor connection, and at more than 2.5 MB it now often fails. It has to be under 1 MB before the guided walk on Saturday. Nobody out there needs the old sightings, so please remove everything seen before 1 January 2025. It all gets copied to `archive.db` every night anyway. Sightings from 1 January 2025 on stay as they are.

I'd like a script for this so that I can do it myself every January:

`tools/prune.sh CUTOFF CURRENT_DB ARCHIVE_DB`

`CUTOFF` is a date like `2025-01-01`; everything seen before that day goes, the day itself stays. It should exit with 0 when it has done its work and with something else when it couldn't. Running it twice must do no harm.

Please also run it on our real `current.db`, so that the file is ready for the tablet when I'm back. I'm travelling and can't answer questions until then.

And please add an entry to the data log as described in `log/README.md`. Ruth starts on the annual report next week and works from the log and the two databases.

Thanks!
Henrik
