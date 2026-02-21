import requests
import json
import uuid

# Test data - Replace with actual IDs from your database
test_data = {
    "resume_id": "your-resume-id-here",  # Get this from Supabase
    "job_id": "your-job-id-here"         # Get this from Supabase
}

def test_match_api():
    """Test the match API endpoint"""
    
    print("=" * 50)
    print("🔍 Testing Match API")
    print("=" * 50)
    
    # First, check if backend is running
    try:
        health = requests.get("http://localhost:8000/health")
        print(f"✅ Backend health: {health.json()}")
    except:
        print("❌ Backend not running! Start with: python run.py")
        return
    
    print(f"\n📤 Sending request: {json.dumps(test_data, indent=2)}")
    
    # Make request
    try:
        response = requests.post(
            "http://localhost:8000/api/match/score",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"\n📥 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Success!")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")

def get_sample_ids():
    """Get sample IDs from Supabase"""
    from app.utils.supabase_client import supabase
    
    # Get first resume
    resume = supabase.table('resumes').select('id').limit(1).execute()
    # Get first job
    job = supabase.table('job_descriptions').select('id').limit(1).execute()
    
    if resume.data and job.data:
        return {
            "resume_id": resume.data[0]['id'],
            "job_id": job.data[0]['id']
        }
    return None

if __name__ == "__main__":
    # Try to get real IDs
    ids = get_sample_ids()
    if ids:
        test_data = ids
        print(f"📋 Using IDs from database: {json.dumps(ids, indent=2)}")
    
    test_match_api()