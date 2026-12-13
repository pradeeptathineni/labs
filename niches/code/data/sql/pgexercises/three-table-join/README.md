# Join Members, Bookings, and Facilities

Source: [PostgreSQL Exercises](https://pgexercises.com/questions/joins/threejoin.html)

## Exercise definition

Join three relational tables and verify duplicate handling, projection, and result ordering.

Follow the linked exercise for its requirements. The checks below define what I want to verify in my attempt; extensions are my additions.

## Before starting

The free browser query runner is enough. A local PostgreSQL setup is optional; inspect dataset terms before retaining the sample database. Keep the source’s published answer hidden until after the attempt.

## Checks

- Save the personal query and compare its rows and ordering with the source’s expected results.
- Explain the intermediate join relationships and why repeated bookings can produce duplicate output.
- Extension: compare results before and after deduplication and explain the difference.

## Solution

Query: [`answer.sql`](answer.sql). It joins members to bookings by `memid`, then bookings to facilities by `facid`. Filtering to the two tennis courts before projection limits the result; `DISTINCT` removes repeated member/facility pairs created by multiple bookings, and the final ordering is by member then facility.

I loaded the published `clubdata.sql` into a disposable PostgreSQL 16 container and ran the query. It returned 46 unique member/facility rows. A separate count found 797 tennis-court booking rows mapping to 46 unique pairs, with 36 pairs repeated by multiple bookings. The rows matched the exercise's expected result. The source page exposed its published query before I wrote mine, so this was a worked join and duplicate-handling verification, not a blind attempt. The sample database was not added to the repository.

## Takeaways

## Applications
