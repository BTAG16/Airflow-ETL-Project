# Twitter ETL Project with Apache Airflow and AWS

## Overview

This project demonstrates an **ETL pipeline** that extracts tweets from X (formerly Twitter), transforms them into structured data, and loads them to an **AWS S3 bucket**. The entire process is orchestrated using **Apache Airflow** running on an **AWS EC2 instance**.

The pipeline runs entirely on a **Free Tier EC2 instance** (Ubuntu AMI, t2.micro) with an added **2 GiB swap file** to handle processing.

---

## Architecture

1. **Extraction**: Tweets are retrieved from the X API using **Tweepy**
2. **Transformation**: Data is structured into a **Pandas DataFrame** with fields: `user`, `text`, `like_count`, `retweet_count`, `created_at`
3. **Loading**: Data is saved to an **S3 bucket** (`rume-airflow-bucket`) using `s3fs`
4. **Orchestration**: The ETL process is scheduled and managed with **Airflow DAGs**

**Workflow Diagram**  
![Workflow Diagram](path/to/workflow_diagram.png)

---

## Project Structure

```
twitter-airflow-etl/
├── dags/
│   └── twitter_dag.py          # Airflow DAG definition
├── etl/
│   └── twitter_etl.py          # ETL logic (extract, transform, load)
├── config/
│   └── config.py               # Stores API keys and S3 bucket names
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
└── .gitignore                  # Files to ignore in Git
```

---

## Setup Instructions

### 1. AWS EC2 Instance

- Ubuntu AMI (t2.micro)
- Added 2 GiB swap space for memory-intensive processes
- 8 GB storage
- All processes run on this instance

### 2. Install Dependencies

Run the following commands on your EC2 instance:

```bash
sudo apt update && sudo apt install -y python3-pip
pip3 install apache-airflow pandas tweepy s3fs boto3
```

### 3. Configure Secrets

Edit `config/config.py`:

```python
TWITTER_BEARER_TOKEN = "YOUR_TWITTER_BEARER_TOKEN"
S3_BUCKET = "s3://rume-airflow-bucket"
```

You can also set these values as environment variables. Use `TWITTER_USERNAME`
to extract a timeline other than `JeffBezos`. The DAG now resolves the project
package from its own location, so it imports correctly when Airflow starts from
a different working directory.

Set `XQUIK_EXPORT_PATH` only when you want to replay a local JSON, JSONL, or CSV
export from [Xquik](https://docs.xquik.com) through the same ETL output. Leave it
unset to keep using the Tweepy extraction path. Use `OUTPUT_PATH` to write the
result to a specific local path instead of S3.

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.

### 4. Running Airflow

Start Airflow standalone:

```bash
airflow standalone
```

- Place DAG file (`twitter_dag.py`) in Airflow's `dags/` folder
- The DAG will schedule the ETL process according to the configuration

![Airflow Interface]<img width="1903" height="960" alt="Screenshot 2025-08-15 122137" src="https://github.com/user-attachments/assets/a3d4035d-0086-4c29-bbc0-80c79d603ca1" />


### 5. S3 Bucket Output

The ETL pipeline saves processed CSV files to the S3 bucket:

- **Bucket name**: `rume-airflow-bucket`
- **Example file**: `jeffbezos_twitter_data.csv`

![S3 Bucket]<img width="1497" height="448" alt="Screenshot 2025-08-15 122222" src="https://github.com/user-attachments/assets/98c6135f-7534-402f-b6ee-ae69fa83b29a" />


---

## Example Output

The final CSV contains the following fields:

| user      | text                    | like_count | retweet_count | created_at          |
|-----------|-------------------------|------------|---------------|---------------------|
| JeffBezos | "Sample tweet text..."  | 120        | 10            | 2025-08-15 12:34    |


---

## Dependencies

- Python 3.x
- Apache Airflow
- Pandas
- Tweepy
- s3fs
- AWS CLI / boto3

Install all dependencies with:

```bash
pip install -r requirements.txt
```

---

## Notes

- This project uses AWS Free Tier for EC2 and S3
- Swap memory was added to handle t2.micro instance limitations
- Ensure your Twitter API token has permissions to access the user timeline

---

## Screenshots / Images

Replace the placeholders with actual screenshots:

- **CMD Output**: `path/to/cmd_screenshot.png`
- **Airflow UI**: `path/to/airflow_ui.png`
- **S3 Bucket**: `path/to/s3_bucket.png`

---

## License

This project is released under the MIT License. See LICENSE for details.
