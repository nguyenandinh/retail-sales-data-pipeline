# Retail Sales Data Engineering Pipeline

## Project Overview 

This project demonstrates an end-to-end ETL pipeline for retail sales data.

The pipeline extracts raw sales data from CSV files, validates data quality, transforms and cleans the data using PySpark, stores the processed dataset in Parquet format, and loads the final data into PostgreSQL for SQL analytics.

The project focuses on practical data engineering concepts including: 

- ETL pipeline design
- Data quality validation
- Data cleaning and transformation with PySpark
- Columnar storage using Parquet
- PostgreSQL data loading
- Idempotent data loading
- SQL analytics  

## Architecture 

```text
Raw CSV
   |
   v
Python / Pandas
   |
   v
Data Quality Validation
   |
   v
PySpark Transformation
   |
   v
Processed Parquet
   |
   v
Python / Psycopg
   |
   v
PostgreSQL
   |
   v
SQL Analytics
```

## Tech Stack
- **Python 3.11** - Core programming language for the ETL pipeline
- **Pandas** - Raw data extraction and data quality validation
- **PySpark 4.0.1** - Data cleaning and transformation
- **Apache Parquet** - Columnar storage for processed data
- **PostgreSQL 18** - Relational database for storing transformed sales data
- **Psycopg 3** - PostgreSQL adapter for Python
- **SQL** - Data analysis and aggregation
- **Git** - Version control

## Project Structure

```text
retail-sales-data-pipeline/
│
├── data/
│   ├── raw/
│   │   └── orders.csv
│   └── processed/
│       └── orders/              # Generated Parquet dataset
│
├── src/
│   ├── extract.py               # Extract raw CSV data
│   ├── validate.py              # Validate data quality
│   ├── transform.py             # Clean and transform data with PySpark
│   └── load.py                  # Load processed data into PostgreSQL
│
├── sql/
│   ├── schema.sql               # PostgreSQL table definition
│   └── analytics.sql            # Analytical SQL queries
│
├── tests/                       # Automated local and PostgreSQL tests
│
├── .env.example                 # Example database configuration
├── .gitignore
├── requirements.txt             # Python dependencies
└── README.md
```

## Data Quality

The raw dataset intentionally contains data quality issues to simulate common problems in real-world retail data.

| Data Quality Issue | Example | Validation Rule |
|---|---|---|
| Missing customer ID | `ORD008` | `customer_id` is null |
| Missing region | `ORD009` | `region` is null |
| Duplicate order | `ORD002` | Duplicate `order_id` |
| Invalid quantity type | `ORD010` | `quantity = "abc"` |
| Invalid quantity value | `ORD006` | `quantity <= 0` |
| Invalid unit price | `ORD007` | `unit_price <= 0` |

The validation step reports data quality issues without modifying the raw source data.

During transformation, PySpark applies cleaning rules to:

- Safely convert `quantity` to integer.
- Remove invalid or non-positive quantities.
- Remove non-positive unit prices.
- Remove records with missing `customer_id` or `region`.
- Remove duplicate `order_id` records.
- Calculate `total_amount` as `quantity * unit_price`.

After applying the cleaning rules, the dataset is reduced from **11 raw records to 5 valid records**.

## ETL Pipeline

### 1. Extract

Raw retail order data is extracted from a CSV file using Pandas.

```text
data/raw/orders.csv
```

### 2. Validate

The validation step checks the raw dataset for:

- Missing values
- Duplicate order IDs
- Invalid quantity data types
- Non-positive quantities
- Non-positive unit prices

### 3. Transform

PySpark is used to clean and transform the dataset.

The transformation includes:

- Safe data type conversion
- Invalid record filtering
- Missing value handling
- Deduplication
- Sales amount calculation

The transformed data is written to Parquet:

```text
data/processed/orders/
```

### 4. Load

The processed Parquet dataset is read using Pandas and loaded into PostgreSQL using Psycopg.

The load process uses:

```sql
ON CONFLICT (order_id) DO NOTHING
```

to prevent duplicate orders when the pipeline is executed multiple times.

This makes the load process idempotent: rerunning the pipeline does not create duplicate records in the target table.

## Database Schema

The processed retail sales data is loaded into a PostgreSQL `orders` table.

| Column | Data Type | Description |
|---|---|---|
| `order_id` | VARCHAR(20) | Unique order identifier and primary key |
| `order_date` | DATE | Order transaction date |
| `customer_id` | VARCHAR(20) | Customer identifier |
| `product_id` | VARCHAR(20) | Product identifier |
| `category` | VARCHAR(50) | Product category |
| `quantity` | INTEGER | Number of products ordered |
| `unit_price` | BIGINT | Unit price in VND |
| `region` | VARCHAR(50) | Sales region |
| `total_amount` | BIGINT | Total order amount (`quantity * unit_price`) |

The `order_id` column is defined as the primary key to enforce uniqueness and support idempotent loading.

The table schema is defined in:

```text
sql/schema.sql
```

## SQL Analytics

The project includes SQL queries for basic retail sales analysis.

### Sales by Region

```sql
SELECT
    region,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY region
ORDER BY total_sales DESC;
```

### Sales by Category

```sql
SELECT
    category,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY category
ORDER BY total_sales DESC;
```

### Daily Sales

```sql
SELECT
    order_date,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY order_date
ORDER BY order_date ASC;
```

### Top 3 Products by Sales

```sql
SELECT
    product_id,
    SUM(total_amount) AS total_sales
FROM orders
GROUP BY product_id
ORDER BY total_sales DESC
LIMIT 3;
```

Additional analytical queries are available in:

```text
sql/analytics.sql
```

## How to Run

### 1. Prerequisites

Make sure the following software is installed:

- Python 3.11
- Java 17
- PostgreSQL
- Git

> On Windows, running PySpark with local Hadoop filesystem operations may also require compatible Hadoop utilities such as `winutils.exe`.

### 2. Clone the Repository

```bash
git clone <your-repository-url>
cd retail-sales-data-pipeline
```

### 3. Create a Python Environment

Using Conda:

```bash
conda create -n retail-etl python=3.11
conda activate retail-etl
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 4. Configure Database Connection

Copy `.env.example` to `.env` and update the PostgreSQL credentials.

Example:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_sales
DB_USER=postgres
DB_PASSWORD=your_password
```

The `.env` file is excluded from Git to prevent database credentials from being committed to the repository.

### 5. Create the PostgreSQL Database

Connect to PostgreSQL:

```bash
psql -U postgres
```

Create the database:

```sql
CREATE DATABASE retail_sales;
```

Exit PostgreSQL:

```text
\q
```

Create the required tables:

```bash
psql -U postgres -d retail_sales -f sql/schema.sql
```

### 6. Run the Pipeline

Extract and inspect the raw data:

```bash
python src/extract.py
```

Run data quality validation:

```bash
python src/validate.py
```

Clean and transform the data with PySpark:

```bash
python src/transform.py
```

Load the processed Parquet data into PostgreSQL:

```bash
python src/load.py
```

### 7. Verify the Loaded Data

Connect to the database:

```bash
psql -U postgres -d retail_sales
```

Check the number of loaded records:

```sql
SELECT COUNT(*) FROM orders;
```

Expected result:

```text
5
```

### 8. Run Analytics Queries

The analytical queries are available in:

```text
sql/analytics.sql
```

They can be executed with:

```bash
psql -U postgres -d retail_sales -f sql/analytics.sql
```

## Key Engineering Concepts

This project demonstrates several core data engineering concepts:

- **Separation of concerns** - Extraction, validation, transformation, and loading are implemented as separate pipeline stages.
- **Data quality validation** - Invalid data is detected before transformation.
- **Raw data preservation** - Source CSV data remains unchanged during processing.
- **Columnar storage** - Cleaned data is stored in Parquet format before database loading.
- **Idempotent loading** - PostgreSQL primary keys and `ON CONFLICT DO NOTHING` prevent duplicate orders during reruns.
- **Reproducibility** - Dependencies, environment configuration, and execution steps are documented for rebuilding the pipeline.

## Future Improvements

The current pipeline is designed as a learning and portfolio project. Potential improvements include:

- Define explicit PySpark schemas instead of relying on schema inference.
- Store rejected records separately with rejection reasons instead of only filtering them out.
- Add automated data quality and transformation tests.
- Implement incremental data loading for larger datasets.
- Add pipeline orchestration and scheduling.
- Introduce logging and pipeline monitoring.
- Extend the PostgreSQL model toward a dimensional data warehouse design.

## Future Improvements

The current pipeline is designed as a learning and portfolio project. Potential improvements include:

- Define explicit PySpark schemas instead of relying on schema inference.
- Store rejected records separately with rejection reasons instead of only filtering them out.
- Add automated data quality and transformation tests.
- Implement incremental data loading for larger datasets.
- Add pipeline orchestration and scheduling.
- Introduce logging and pipeline monitoring.
- Extend the PostgreSQL model toward a dimensional data warehouse design.

## Reproducible execution and regression tests

From the repository root, with Python 3.11+ and Java 17+:

```bash
python -m pip install -r requirements.txt
python run_pipeline.py --skip-load
python -m pytest -q
```

The sample regression test checks all five valid orders, unique IDs, and
118,500,000 VND in total sales. To run the full pipeline, configure `.env`
using `.env.example`, provision PostgreSQL, then run `python run_pipeline.py`.
The loader initializes the table if needed. Loading is insert-only idempotent:
existing order IDs are skipped, not updated.

GitHub Actions also provisions a disposable PostgreSQL database and verifies
two consecutive loads and all analytical queries. This integration test is
opt-in locally using `RUN_POSTGRES_TESTS=1` with DB_* variables pointing to a
fresh test database.
