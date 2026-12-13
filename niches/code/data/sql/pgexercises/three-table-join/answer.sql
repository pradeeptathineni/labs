SELECT DISTINCT
    members.firstname || ' ' || members.surname AS member,
    facilities.name AS facility
FROM cd.members AS members
JOIN cd.bookings AS bookings
    ON bookings.memid = members.memid
JOIN cd.facilities AS facilities
    ON facilities.facid = bookings.facid
WHERE facilities.name IN ('Tennis Court 1', 'Tennis Court 2')
ORDER BY member, facility;
