import duckdb

sql = """
SELECT p.number, p.author, r.reviewer
FROM 'data/pull_requests.csv' p
JOIN 'data/reviews.csv' r ON r.number = p.number
WHERE r.approved_commit <> p.final_commit
"""
for row in duckdb.sql(sql).fetchall():
    print("Code added after approval:", row)