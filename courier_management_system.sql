-- Create the database
CREATE DATABASE IF NOT EXISTS courier_management;

-- Use the database
USE courier_management;

-- Create the Admins table
CREATE TABLE Admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL -- Passwords should ideally be hashed
);

CREATE TABLE Customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(15),
    address TEXT
);

CREATE TABLE CourierRequests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    pickup_address TEXT,
    delivery_address TEXT,
    package_description TEXT,
    status ENUM('Pending', 'Scheduled', 'Delivered', 'Cancelled') DEFAULT 'Pending',
    scheduled_date DATE,
    estimated_delivery_date DATE,
    FOREIGN KEY (customer_id) REFERENCES Customers(id)
);

CREATE INDEX idx_status ON CourierRequests(status);


CREATE TABLE StatusLogs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    courier_id INT NOT NULL,
    status ENUM('Pending', 'Scheduled', 'Completed', 'Cancelled') NOT NULL,
    change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (courier_id) REFERENCES CourierRequests(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(15) NOT NULL UNIQUE,
    address TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert a sample admin for testing purposes
INSERT INTO Admins (username, password) VALUES
('test_user', 'password123'); 


CREATE TABLE Courier (
    courier_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    availability_status ENUM('Available', 'Busy') DEFAULT 'Available',
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    assigned_courier_requests INT,  -- This column will link to the number of assigned requests, can be used to track assignments
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE CourierUpdatesLog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    courier_request_id INT,
    update_description TEXT,
    update_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (courier_request_id) REFERENCES CourierRequests(id)
);
	




DELIMITER $$

CREATE PROCEDURE InsertCourierRequest(
    IN p_name VARCHAR(255),
    IN p_email VARCHAR(255),
    IN p_phone VARCHAR(15),
    IN p_pickup_address TEXT,
    IN p_delivery_address TEXT,
    IN p_package_description TEXT
)
BEGIN
    INSERT INTO CourierRequests (name, email, phone, pickup_address, delivery_address, package_description, status)
    VALUES (p_name, p_email, p_phone, p_pickup_address, p_delivery_address, p_package_description, 'Pending');
END $$

DELIMITER ;


DELIMITER $$

CREATE TRIGGER UpdateScheduledCourier
AFTER UPDATE ON CourierRequests
FOR EACH ROW
BEGIN
    IF NEW.status = 'Scheduled' THEN
        SET NEW.scheduled_date = NOW();
        SET NEW.estimated_delivery_date = DATE_ADD(NOW(), INTERVAL FLOOR(1 + (RAND() * 7)) DAY);
    END IF;
END $$

DELIMITER ;


--nested query

SELECT * FROM Customers 
WHERE id IN (
    SELECT customer_id 
    FROM courierrequests 
    WHERE status = 'Pending'
);

SELECT * FROM courierrequests 
WHERE customer_id IN (
    SELECT customer_id 
    FROM courierrequests 
    WHERE status = 'Scheduled'
);


--join queries
--JOIN queries to fetch data from multiple tables. Below are some examples
--joining names
SELECT r.id, r.customer_id, r.pickup_address, r.delivery_address, r.package_description, r.status
FROM courierrequests r
WHERE r.status = 'Pending';


SELECT r.id, c.name, r.pickup_address, r.delivery_address, r.package_description, r.status
FROM courierrequests r
JOIN Customers c ON r.customer_id = c.id
WHERE r.status = 'Pending';


--aggregate queries


SELECT COUNT(*) AS scheduled_count
FROM courierrequests
WHERE status = 'Scheduled';


SELECT customer_id, COUNT(*) AS pending_requests
FROM courierrequests
WHERE status = 'Pending'
GROUP BY customer_id;



SELECT scheduled_date, COUNT(*) AS scheduled_count
FROM courierrequests
WHERE status = 'Scheduled'
GROUP BY scheduled_date;


--Aggregate Query Example with JOIN

SELECT c.name, COUNT(r.id) AS pending_requests
FROM courierrequests r
JOIN Customers c ON r.customer_id = c.id
WHERE r.status = 'Pending'
GROUP BY c.name;








