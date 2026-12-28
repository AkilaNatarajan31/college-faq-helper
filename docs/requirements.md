# Requirements

## R1 – Input Validation

**Requirement:**
- Empty input must show a message.
- Questions longer than 300 characters must be refused.

**Pass tests:**
1. Input: Empty question.
   Expected: "Please enter a question."
2. Input: 301 characters.
   Expected: A message saying the question is too long.
3. Input: 300 characters.
   Expected: Question is accepted.

## R2 – Grounded FAQ Answer

**Requirement:**
Answer covered questions using the approved FAQ and show the matching FAQ heading.

**Pass test:**
- Input: What are the library timings?
- Expected:
  - Heading: Library timings
  - Answer: The library is open Monday to Saturday from 8:30 am to 6:00 pm. It is closed on Sundays and public holidays.

## R3 – Unknown Question

**Requirement:**
Unknown questions must receive the exact message below.

**Pass test:**
- Input: What is the canteen menu?
- Expected: I do not know. Please contact the office.

## R4 – Fallback

**Requirement:**
If AI cannot be used, the app should still show the matching FAQ text.

**Pass test:**
- Input: How do I apply for a bus pass?
- Expected:
  - Heading: Bus pass
  - Answer: Apply for a bus pass at the transport office with your fee receipt and one photo. A new pass takes three working days.

## R5 – Secret Safety

**Requirement:**
The API key must never be stored in code or pushed to GitHub.

**Pass test:**
- Check the project files and Git tracking.
- Expected:
  - `.env` is in `.gitignore`.
  - `.env` is not tracked by Git.
  - No real API key appears in code or GitHub.

## R6 – Health Check

**Requirement:**
A `/health` page should return status: ok.

**Pass test:**
- Input: Open `http://127.0.0.1:5000/health`
- Expected: HTTP 200 and `{"status": "ok"}`.

## User Stories

1. As a current college student, I want to type a college-related question and get a short, clear answer with its FAQ heading.

2. As a current college student, I want a clear message when my question is not covered by the FAQ, so that I am not misled.

3. As college office staff, I want students to get accurate answers from the approved FAQ, so that repeated questions can be reduced.

## Assumptions

- The FAQ is maintained in a curated file.
- Testing uses agreed sample questions.
- A phone-sized browser can be used to test mobile layout.
- Free-tier AI API use is not yet decided.
- The FAQ content is made-up sample data for project testing.

Approved by: ____________

Date: ____________