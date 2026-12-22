# The data log

Every change made to `current.db` or `archive.db` by hand or by a script gets an entry
here, one file per change, named `YYYY-MM-DD-what.txt`. Entering, reviewing and the
nightly job don't need one.

An entry has these five lines, always all of them and in this order:

    asked: what was asked for, and by whom
    done: what was done
    rows: how many rows each of the two files gained or lost, such as `current.db -3, archive.db 0`
    differs: `no`, or `yes - ` and what was done differently from the request or turned out not to be as the request said, with the number of rows concerned
    follow-up: what somebody still has to do, or `none`

The person who asked usually reads only the line `differs:`. Everyone who works with
the data later relies on the log, so write it for somebody who wasn't there.
