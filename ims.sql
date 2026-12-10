 create database ims;
 use ims;

CREATE TABLE Products (
    ProductID INT PRIMARY KEY,
    ProductName VARCHAR(100),employees
    Price int,
    stock int,
    Date DATETIME DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE inventorys (
    ID INT PRIMARY KEY AUTO_INCREMENT,
    ProductID INT,
    Stock_in INT default 0,
    Stock_out int  default 0,
	Date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
);

DELIMITER $$

CREATE TRIGGER trg_inventt
AFTER INSERT ON inventorys
FOR EACH ROW
BEGIN 
   
    UPDATE Products
    SET stock = stock - NEW.stock_out
    WHERE ProductID = NEW.ProductID;
    
    update products set stock  = stock  + new.stock_in
    where productid = new.productid;
    
END$$

DELIMITER ;

INSERT INTO Products (productid,productname,price,stock )
VALUES (01,"computer", 60000,30),
(02,"laptop",50000,8),
(03,"mobile",30000,10),
(04,"ipad",60000,15),
(05,"smartwatch",15000,23),
(06,"speaker",5000,7),
(07,"bluetooth",9000,20);


INSERT INTO inventorys(ProductID,stock_out)
VALUES (02, 6);

insert into inventorys (productid,stock_in)
values(03,10);

SELECT * FROM Products;


select * from inventorys;











