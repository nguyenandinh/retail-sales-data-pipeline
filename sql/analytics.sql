--Total amount base on region
SELECT 
    region,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY region 
ORDER BY total_sales DESC 

--Total amount base on category
SELECT
    category,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY category
ORDER BY total_sales DESC

--Total sales by date
SELECT 
    order_date,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY order_date
ORDER BY total_sales ASC;

--Top 3 
SELECT 
    product_id,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY product_id
ORDER BY total_sales DESC
LIMIT 3;

--Most sales by category
SELECT
    category,
    SUM(quantity) AS total_quantity
FROM orders
GROUP BY category
HAVING SUM(quantity) = (
    SELECT MAX(total_quantity)
    FROM (
        SELECT
            category,
            SUM(quantity) AS total_quantity
        FROM orders
        GROUP BY category
    ) AS category_totals
);