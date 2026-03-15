
CREATE DATABASE marksheet;

use marksheet;
CREATE TABLE results (
    fname VARCHAR(50),
    lname VARCHAR(50),
    enrollment VARCHAR(20),
    division VARCHAR(10),
    semester INT,
    ds DOUBLE,
    laravel DOUBLE,
    c_language DOUBLE,
    java DOUBLE,
    python DOUBLE
);


INSERT INTO results 
(fname, lname, enrollment, division, semester, ds, laravel, c_language, java, python)
VALUES
('Het', 'D', '12345678901276', 'A', 5, 87, 65, 43, 78, 66),
('Milan', 'Patel', '12354364586755', 'C', 6, 77, 65, 34, 87, 98);

SELECT * FROM results;
