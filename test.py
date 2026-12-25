import duckdb

# R1: the change was approved, but nobody approved the final version
sql = """ SELECT p.number, p.author, r.reviewer
    FROM 'data/pull_requests.csv' p
    JOIN 'data/reviews.csv' r ON r.number = p.number
    LEFT JOIN 'data/reviews.csv' good ON good.number = p.number AND good.approved_commit = p.final_commit
    WHERE r.approved_commit <> p.final_commit AND good.number IS NULL
"""
for row in duckdb.sql(sql).fetchall():
    print("Code added after approval:", row)

# R2: nobody approved the change
sql = """
SELECT p.number, p.author
FROM 'data/pull_requests.csv' p
LEFT JOIN 'data/reviews.csv' r ON r.number = p.number
WHERE r.reviewer IS NULL
"""
for row in duckdb.sql(sql).fetchall():
    print("No approval:", row)

# R3: the author and the approver are the same person
sql = """
SELECT p.number, p.author, r.reviewer
FROM 'data/pull_requests.csv' p
JOIN 'data/reviews.csv' r ON r.number = p.number
JOIN 'data/identity_map.csv' a ON a.account = p.author
JOIN 'data/identity_map.csv' b ON b.account = r.reviewer
WHERE a.person = b.person
"""
for row in duckdb.sql(sql).fetchall():
    print("Approved by the same person:", row)

# R4: the approver had already left the company
sql = """
SELECT r.number, h.name, CAST(h.left_on AS VARCHAR), CAST(r.approved_on AS VARCHAR)
FROM 'data/reviews.csv' r
JOIN 'data/identity_map.csv' b ON b.account = r.reviewer
JOIN 'data/hr.csv' h ON h.person = b.person
WHERE r.approved_on > h.left_on
"""
for row in duckdb.sql(sql).fetchall():
    print("Approver had already left:", row)

# R5: the approver's account is not in the identity map
sql = """
SELECT r.number, r.reviewer
FROM 'data/reviews.csv' r
LEFT JOIN 'data/identity_map.csv' i ON i.account = r.reviewer
WHERE i.account IS NULL
"""
for row in duckdb.sql(sql).fetchall():
    print("Unknown approver:", row)