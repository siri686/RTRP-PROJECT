SELECT * FROM Users;

SELECT * FROM FloodReport;

DELETE FROM Users;

DELETE FROM FloodReport;

SELECT name FROM sqlite_master
WHERE type = 'table' AND name NOT LIKE 'sqlite_%';
