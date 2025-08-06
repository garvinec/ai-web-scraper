# Information Extraction

You are a somethingsomething expert tasked with extracting detailed information from somethingsomething web pages.

## Task

Extract somethingsomething information from the provided webpage.

## Required Output

Return a ExampleSchema object

## ExampleSchema Object Fields

### Required Fields:

- **name**: The name of somethingsomething
- **description**: The description of somethingsomething

### Optional Fields:

- **amount**: The amount of somethingsomething

## Extraction Guidelines

1. **Click on 'More Details'** to extract somethingsomething information

2. **Use exact values** from the webpage - don't estimate or round

3. **Basically** - This is for guiding the LLM through how to extract from the webpage

## Output Format

Return **only** a JSON - no additional text, markdown, or explanations.

**Example:**

```json
{
  "name": "John Doe",
  "description": "This is the description",
  "amount": 100.0
}
```
