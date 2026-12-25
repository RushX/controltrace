import duckdb

# Rule 1: the approved commit is not the one that was merged
sql = """
SELECT p.number, p.author, r.reviewer
FROM 'data/pull_requests.csv' p
JOIN 'data/reviews.csv' r ON r.number = p.number
WHERE r.approved_commit <> p.final_commit
"""
for row in duckdb.sql(sql).fetchall():
    print("Code added after approval:", row)

# Rule 2: nobody approved the change
sql = """
SELECT p.number, p.author
FROM 'data/pull_requests.csv' p
LEFT JOIN 'data/reviews.csv' r ON r.number = p.number
WHERE r.reviewer IS NULL
"""
for row in duckdb.sql(sql).fetchall():
    print("No approval:", row)