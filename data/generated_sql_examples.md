# Text-to-SQL Generated Examples

Generated at: 2026-12-24T02:10:27.191398+00:00

Model: Qwen2.5-Coder-7B-Instruct

Each SQL query was generated using the TextToSQLPipeline and passed through SQL validation.

---

## Example 1

**Natural-language description:**

List the first and last names of all people in the database.

**Generated SQL:**

```sql
SELECT FIRST_NAME, LAST_NAME FROM PERSON;
```

**Status:** Successfully generated and validated.

---

## Example 2

**Natural-language description:**

Find the first and last names and nationalities of people born after January 1, 1990.

**Generated SQL:**

```sql
SELECT 
    FIRST_NAME, 
    LAST_NAME, 
    NATIONALITY 
FROM 
    PERSON 
WHERE 
    DATE_OF_BIRTH > TO_DATE('01-JAN-1990', 'DD-MON-YYYY');
```

**Status:** Successfully generated and validated.

---

## Example 3

**Natural-language description:**

List each person's first name, last name, educational institution, and field of study.

**Generated SQL:**

```sql
SELECT 
    p.FIRST_NAME,
    p.LAST_NAME,
    e.INSTITUTION,
    e.FIELD_OF_STUDY
FROM 
    PERSON p
JOIN 
    EDUCATION e ON p.PERSON_ID = e.PERSON_ID;
```

**Status:** Successfully generated and validated.

---

## Example 4

**Natural-language description:**

Find the first and last names of people, their employers, and their job titles.

**Generated SQL:**

```sql
SELECT 
    p.FIRST_NAME,
    p.LAST_NAME,
    e.COMPANY_NAME,
    e.JOB_TITLE
FROM 
    PERSON p
JOIN 
    EMPLOYMENT e ON p.PERSON_ID = e.PERSON_ID;
```

**Status:** Successfully generated and validated.

---

## Example 5

**Natural-language description:**

List the first and last names of people and the hobbies they are interested in.

**Generated SQL:**

```sql
SELECT p.FIRST_NAME, p.LAST_NAME, h.HOBBY_NAME
FROM PERSON p
JOIN PERSON_HOBBY ph ON p.PERSON_ID = ph.PERSON_ID
JOIN HOBBY h ON ph.HOBBY_ID = h.HOBBY_ID;
```

**Status:** Successfully generated and validated.

---

## Example 6

**Natural-language description:**

Find the first and last names of all people along with their contact information.

**Generated SQL:**

```sql
SELECT 
    p.FIRST_NAME,
    p.LAST_NAME,
    pc.CONTACT_TYPE,
    pc.CONTACT_VALUE
FROM 
    PERSON p
JOIN 
    PERSON_CONTACT pc ON p.PERSON_ID = pc.PERSON_ID;
```

**Status:** Successfully generated and validated.

---

## Example 7

**Natural-language description:**

List each person's first name, last name, city, and country based on their addresses.

**Generated SQL:**

```sql
SELECT 
    p.FIRST_NAME,
    p.LAST_NAME,
    a.CITY,
    a.COUNTRY
FROM 
    PERSON p
JOIN 
    PERSON_ADDRESS pa ON p.PERSON_ID = pa.PERSON_ID
JOIN 
    ADDRESS a ON pa.ADDRESS_ID = a.ADDRESS_ID;
```

**Status:** Successfully generated and validated.

---

## Example 8

**Natural-language description:**

Find the first and last names of people who have travelled to Italy.

**Generated SQL:**

```sql
SELECT p.FIRST_NAME, p.LAST_NAME
FROM PERSON p
JOIN TRAVEL t ON p.PERSON_ID = t.PERSON_ID
WHERE t.DESTINATION_COUNTRY = 'Italy';
```

**Status:** Successfully generated and validated.

---

## Example 9

**Natural-language description:**

Find the first and last names of people who have participated in social events.

**Generated SQL:**

```sql
SELECT DISTINCT p.FIRST_NAME, p.LAST_NAME
FROM PERSON p
JOIN PERSON_EVENT pe ON p.PERSON_ID = pe.PERSON_ID;
```

**Status:** Successfully generated and validated.

---

## Example 10

**Natural-language description:**

Find the first and last names of people who have more than one education record.

**Generated SQL:**

```sql
SELECT p.FIRST_NAME, p.LAST_NAME
FROM PERSON p
JOIN EDUCATION e ON p.PERSON_ID = e.PERSON_ID
GROUP BY p.PERSON_ID, p.FIRST_NAME, p.LAST_NAME
HAVING COUNT(e.EDUCATION_ID) > 1;
```

**Status:** Successfully generated and validated.

---

## Summary

- Total questions: 10
- Successfully generated and validated: 10
- Failed: 0
