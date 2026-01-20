import sys
import os

# Current directory ko Python path mein add karo
sys.path.insert(0, os.path.dirname(__file__))

from ap_my_profile.main import app
from mangum import Mangum

handler = Mangum(app)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
