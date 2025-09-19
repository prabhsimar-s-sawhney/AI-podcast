# Developer Security Guide

## Quick Reference for Secure Error Handling

### ✅ DO - Use Secure Error Handling

```python
from app.utils.error_handler import ErrorHandler

@app.post("/api/endpoint")
async def my_endpoint():
    try:
        # Your endpoint logic here
        result = some_operation()
        return result
    except ValidationError as e:
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="validation",
            context="endpoint_name"
        )
    except DatabaseError as e:
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="database_error",
            context="endpoint_name"
        )
    except Exception as e:
        ErrorHandler.log_and_raise_safe_error(
            error=e,
            error_type="generic",
            context="endpoint_name"
        )
```

### ❌ DON'T - Expose Raw Errors

```python
# NEVER DO THIS
try:
    risky_operation()
except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))  # ❌ SECURITY RISK
```

## Available Error Types

| Error Type | User Message | When to Use |
|------------|--------------|-------------|
| `podcast_creation` | "Unable to create podcast at this time" | Podcast creation failures |
| `podcast_fetch` | "Unable to retrieve podcast information" | Podcast retrieval errors |
| `podcast_list` | "Unable to load podcast list" | Listing operations |
| `script_fetch` | "Unable to retrieve script" | Script-related errors |
| `database_error` | "A database error occurred" | Any database issues |
| `authentication` | "Authentication failed" | Auth problems |
| `authorization` | "Access denied" | Permission issues |
| `validation` | "The provided data is invalid" | Input validation |
| `generic` | "An unexpected error occurred" | Catch-all errors |

## Context Best Practices

Always provide context to help with debugging:

```python
ErrorHandler.log_and_raise_safe_error(
    error=e,
    error_type="database_error",
    context="user_registration_database_insert"  # Specific context
)
```

## Frontend Error Handling

```javascript
// In your API calls
try {
    const response = await fetch('/api/endpoint');
    const data = await response.json();
    return data;
} catch (error) {
    // Show generic error to user, don't expose backend details
    setError('Something went wrong. Please try again.');
    console.error('API Error:', error); // For debugging only
}
```

## Security Checklist

- [ ] All API endpoints use `ErrorHandler.log_and_raise_safe_error()`
- [ ] No `detail=str(e)` patterns in code
- [ ] Context provided for all error calls
- [ ] Frontend shows generic error messages
- [ ] Sensitive data patterns added to secure logging filter
- [ ] Security tests updated for new endpoints

## Testing Your Implementation

Run the security tests before deploying:

```bash
cd /Users/saurabhacharya/Projects/Nyze/backend
python3 test_security_simple.py
python3 test_final_security_verification.py
```

## Questions?

Check the full documentation in `SECURITY_IMPROVEMENTS_SUMMARY.md` or review the implementation in:
- `app/utils/error_handler.py`
- `app/utils/secure_logging.py`
- `app/utils/global_error_handler.py`
