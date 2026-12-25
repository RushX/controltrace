import csv
import duckdb

findings=[]

def check(rule, problem, sql):
    for row in duckdb.sql(sql).fetchall():
        print(rule, problem, row)
        details=", ".join(str(x) for x in row[1:])
        findings.append([rule, problem, row[0], details])
        
# R1: the change was approved, but nobody approved the final version
sql = """ SELECT p.number, p.author, r.reviewer
    FROM 'data/pull_requests.csv' p
    JOIN 'data/reviews.csv' r ON r.number = p.number
    LEFT JOIN 'data/reviews.csv' good ON good.number = p.number AND good.approved_commit = p.final_commit
    WHERE r.approved_commit <> p.final_commit AND good.number IS NULL
"""
check("R1", "Code added after approval", sql)

# R2: nobody approved the change
sql = """
SELECT p.number, p.author
FROM 'data/pull_requests.csv' p
LEFT JOIN 'data/reviews.csv' r ON r.number = p.number
WHERE r.reviewer IS NULL
"""
check("R2", "No approval", sql)

# R3: the author and the approver are the same person
sql = """ SELECT p.number, p.author, r.reviewer
        FROM 'data/pull_requests.csv' p
        JOIN 'data/reviews.csv' r ON r.number = p.number
        JOIN 'data/identity_map.csv' a ON a.account = p.author
        JOIN 'data/identity_map.csv' b ON b.account = r.reviewer
        WHERE a.person = b.person
"""
check("R3", "Approved by the same person", sql)

# R4: the approver had already left the company
sql = """
SELECT r.number, h.name, CAST(h.left_on AS VARCHAR), CAST(r.approved_on AS VARCHAR)
FROM 'data/reviews.csv' r
JOIN 'data/identity_map.csv' b ON b.account = r.reviewer
JOIN 'data/hr.csv' h ON h.person = b.person
WHERE r.approved_on > h.left_on
"""
check("R4", "Approver had already left", sql)

# R5: the approver's account is not in the identity map
sql = """
SELECT r.number, r.reviewer
FROM 'data/reviews.csv' r
LEFT JOIN 'data/identity_map.csv' i ON i.account = r.reviewer
WHERE i.account IS NULL
"""
check("R5", "Unknown approver", sql)

with open("exceptions.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["rule", "problem", "change", "details"])
    writer.writerows(findings)

print(len(findings), "problems saved to exceptions.csv")

total = duckdb.sql("SELECT COUNT(*) FROM 'data/pull_requests.csv'").fetchall()[0][0]
flagged = len({row[2] for row in findings})

print(total, "changes checked")
print(flagged, "flagged")
print(total - flagged, "passed")