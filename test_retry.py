import asyncio
import sys
sys.path.insert(0, '.')

from src.core.exceptions import ServiceUnavailableError
from src.core.retry import RetryManager

async def test_retry():
    retry_manager = RetryManager(max_attempts=3, initial_delay=0.1)
    
    call_count = 0
    async def failing_function():
        nonlocal call_count
        call_count += 1
        print(f'  Call #{call_count}')
        if call_count < 3:
            raise ServiceUnavailableError('Service down')
        return 'Success!'
    
    print('Testing retry logic...')
    try:
        result = await retry_manager.execute_with_retry(failing_function)
        print(f'  Result: {result}')
        print('✅ Retry test passed')
    except Exception as e:
        print(f'❌ Retry test failed: {e}')

asyncio.run(test_retry())
