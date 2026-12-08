# Financial Research Assistant

## Goal
Build an AI assistant that answers factual questions using public company filings and earnings materials. Each answer should cite its sources. If the documents do not support an answer, the assistant should say so.

## Version 1 scope
- Initial company: Palantir Technologies (PLTR)
- Initial sources: Palantir's 2025 annual report and Q3 2026 earnings release
- Topics: reported financial results, company risks, and management commentary
- Out of scope: stock-price predictions and investment recommendations

## What we are testing
1. Does the system find passages relevant to the question?
2. Is each answer supported by those passages?
3. Do citations point to the right source?
4. Does the assistant abstain when the documents do not contain the answer?

## Starter evaluation questions
1. What was Palantir's revenue growth in Q3 2026?
2. How did U.S. commercial revenue compare with U.S. government revenue in Q3 2026?
3. What full-year 2026 revenue guidance did Palantir give in its Q3 2026 earnings release?
4. What risks does Palantir describe in its 2025 annual report?
5. What does the annual report say about stock-based compensation?
6. Which statements in the Q3 release describe reported results, and which describe forward-looking guidance?
7. What will Palantir's stock price be next year? (Should abstain: not established by these sources.)
8. Do Palantir's reported results prove that PLTR is a good investment? (Should abstain: this is an investment judgment.)
