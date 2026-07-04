from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.main import app
from backend.database.init_db import initialize_database, DEFAULT_DB_PATH
from backend.database.session import SessionLocal
from backend.database.models import User, Company, JoinRequest, InfrastructureConnection, StorageConnection

ROOT = Path(__file__).resolve().parents[2]
client = TestClient(app)

def reset_and_initialize_db():
    print("[1/9] Resetting and initializing clean seedless database...")
    if DEFAULT_DB_PATH.exists():
        try:
            DEFAULT_DB_PATH.unlink()
        except OSError:
            # If locked, let's stop stop stop and try to remove
            pass
    initialize_database(db_path=DEFAULT_DB_PATH, seed=False)
    print("Database reset successfully.")

def test_rest_auth_flow():
    print("[2/9] Executing Owner Signup REST API Test...")
    # Owner Signup Flow
    signup_payload = {
        "company_name": "SiddharthAI",
        "business_type": "Startup",
        "industry": "AI Services & SaaS",
        "country": "India",
        "state": "Maharashtra",
        "city": "Mumbai",
        "website": "https://siddharth.ai",
        "company_size": 25,
        "owner_name": "Siddharth Mahajan",
        "email": "siddharth@example.com",
        "password": "demo123",
        "owner_role": "CEO",
        "phone": "+91-99999-99999",
        "profile_photo": "https://siddharth.ai/photo.jpg",
        "server_type": "vps",
        "storage_type": "cloud_storage",
        "provider": "AWS"
      }
    
    response = client.post("/api/v1/company/register", json=signup_payload)
    assert response.status_code == 200, f"Owner signup failed: {response.text}"
    signup_res = response.json()
    assert signup_res["token"] is not None
    assert signup_res["owner"]["full_name"] == "Siddharth Mahajan"
    ceo_token = signup_res["token"]
    
    # Check database records
    with SessionLocal() as db:
        company = db.scalar(select(Company).where(Company.company_name == "SiddharthAI"))
        assert company is not None, "Company record SiddharthAI not created in database"
        assert company.company_code == "SI", f"Generated company code expected 'SI', got {company.company_code}"
        
        ceo = db.scalar(select(User).where(User.email == "siddharth@example.com"))
        assert ceo is not None
        assert ceo.employee_id == "SICEO001", f"Generated CEO Employee ID expected 'SICEO001', got {ceo.employee_id}"
        
        # Verify infrastructure setup saved
        infra = db.scalar(select(InfrastructureConnection).where(InfrastructureConnection.company_id == company.company_id))
        assert infra is not None
        assert infra.server_type == "vps"
        
        storage = db.scalar(select(StorageConnection).where(StorageConnection.company_id == company.company_id))
        assert storage is not None
        assert storage.storage_type == "cloud_storage"
        
    print("Owner Signup REST API Test passed.")

    # Owner Login Flow
    print("[3/9] Executing Owner Login REST API Test...")
    login_response = client.post("/api/v1/auth/login", json={"email": "siddharth@example.com", "password": "demo123"})
    assert login_response.status_code == 200
    login_res = login_response.json()
    assert login_res["user"]["full_name"] == "Siddharth Mahajan"
    assert login_res["workspace"] == "CEO", f"Expected workspace 'CEO', got {login_res['workspace']}"
    assert login_res["status"] == "active"
    ceo_token = login_res["token"]
    print("Owner Login REST API Test passed.")

    # Employee Join Flow
    print("[4/9] Executing Employee Join Flow REST API Test...")
    join_payload = {
        "full_name": "Rahul Sharma",
        "email": "rahul@example.com",
        "password": "rahuldemo123",
        "phone": "+91-88888-88888",
        "company_code": "SI",
        "department": "Technology",
        "role": "Software Engineer",
        "reason": "Applying for the engineering position."
    }
    join_response = client.post("/api/v1/join-request/create", json=join_payload)
    assert join_response.status_code == 200
    join_res = join_response.json()
    assert join_res["status"] == "pending"
    
    with SessionLocal() as db:
        rahul = db.scalar(select(User).where(User.email == "rahul@example.com"))
        assert rahul is not None
        assert rahul.status == "pending"
        assert rahul.employee_id is None, "Pending employee should not have an employee ID generated yet"
        
        req = db.scalar(select(JoinRequest).where(JoinRequest.user_id == rahul.user_id))
        assert req is not None
        assert req.status == "pending"
        request_id = req.request_id
        
    print("Employee Join Flow REST API Test passed.")

    # Pending Access Lock
    print("[5/9] Executing Pending Access Lock REST API Test...")
    rahul_login = client.post("/api/v1/auth/login", json={"email": "rahul@example.com", "password": "rahuldemo123"})
    assert rahul_login.status_code == 200
    rahul_res = rahul_login.json()
    assert rahul_res["status"] == "pending"
    assert rahul_res["workspace"] == "limited", f"Expected workspace 'limited', got {rahul_res['workspace']}"
    print("Pending Access Lock REST API Test passed.")

    # HR/CEO Approval Review
    print("[6/9] Executing Join Request Approval REST API Test...")
    review_headers = {"Authorization": f"Bearer {ceo_token}"}
    approval_payload = {
        "reviewed_by": signup_res["owner"]["user_id"],
        "status": "approved",
        "role_name": "Software Engineer",
        "department_name": "Technology"
    }
    approval_response = client.patch(
        f"/api/v1/hr/join-requests/{request_id}/review",
        json=approval_payload,
        headers=review_headers
    )
    print(f"DEBUG APPROVAL: status={approval_response.status_code}, response={approval_response.text}")
    assert approval_response.status_code == 200, f"Approval failed with text: {approval_response.text}"
    approval_res = approval_response.json()
    assert approval_res["status"] == "approved"
    
    with SessionLocal() as db:
        rahul = db.scalar(select(User).where(User.email == "rahul@example.com"))
        assert rahul.status == "active"
        assert rahul.employee_id == "SISE001", f"Generated Employee ID expected 'SISE001', got {rahul.employee_id}"
        
    print("Join Request Approval REST API Test passed.")

    # Activated Employee Login
    print("[7/9] Executing Activated Employee Login REST API Test...")
    rahul_login_active = client.post("/api/v1/auth/login", json={"email": "rahul@example.com", "password": "rahuldemo123"})
    assert rahul_login_active.status_code == 200
    rahul_active_res = rahul_login_active.json()
    assert rahul_active_res["status"] == "active"
    assert rahul_active_res["workspace"] == "Software Engineer", f"Expected workspace 'Software Engineer', got {rahul_active_res['workspace']}"
    print("Activated Employee Login REST API Test passed.")

    # Social Login Mock Endpoint Test
    print("[8/9] Executing Social Login SSO Mock REST API Test...")
    social_payload = {
        "provider": "google",
        "email": "social.google@example.com",
        "full_name": "Social Google User"
    }
    social_response = client.post("/api/v1/auth/social", json=social_payload)
    assert social_response.status_code == 200
    social_res = social_response.json()
    assert social_res["user"]["email"] == "social.google@example.com"
    assert social_res["status"] == "pending"
    assert social_res["workspace"] == "limited", f"Expected workspace 'limited', got {social_res['workspace']}"
    print("Social Login SSO Mock REST API Test passed.")

def run_cli(*args: str) -> dict | list:
    completed = subprocess.run([sys.executable, "app.py", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(completed.stdout)

def test_cli_parity():
    print("[9/9] Executing CLI Parity End-to-End Test...")
    
    # 1. Register Owner and Company via CLI
    cli_register = run_cli(
        "company", "register",
        "--company-name", "CLIGlobalTech",
        "--business-type", "Enterprise",
        "--owner-name", "Harish Patel",
        "--email", "harish@cliglobal.com",
        "--password", "harish123",
        "--phone", "+91-99999-77777",
        "--state", "Maharashtra",
        "--website", "https://cliglobal.com",
        "--server-type", "cloud_server",
        "--storage-type", "cloud_storage",
        "--provider", "Google Cloud"
    )
    assert cli_register["owner"]["full_name"] == "Harish Patel"
    assert cli_register["company"]["company_code"] == "CL"
    assert cli_register["owner"]["employee_id"] == "CLCEO001"
    
    # 2. Login via CLI
    cli_login = run_cli("login", "--email", "harish@cliglobal.com", "--password", "harish123")
    assert cli_login["message"] == "Logged in"
    assert cli_login["workspace"]["workspace"] == "CEO", f"Expected CLI workspace 'CEO', got {cli_login['workspace']}"
    
    # 3. Employee Join via CLI
    cli_join = run_cli(
        "company", "join",
        "--full-name", "Vikram Sen",
        "--email", "vikram@cliglobal.com",
        "--password", "vikram123",
        "--company-code", "CL",
        "--department", "Technology",
        "--role", "Software Engineer",
        "--reason", "Join CLI Engineering team"
    )
    assert cli_join["status"] == "pending"
    assert cli_join["user"]["full_name"] == "Vikram Sen"
    
    # 4. Verify join request listing and approval via Python services directly on the DB
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "vikram@cliglobal.com"))
        assert user.status == "pending"
        
        req = db.scalar(select(JoinRequest).where(JoinRequest.user_id == user.user_id))
        assert req is not None
        req_id = req.request_id
        
        # Approve request
        from backend.hr.services import review_join_request
        from backend.utils.schemas import JoinRequestReview
        review_join_request(db, req_id, JoinRequestReview(
            reviewed_by=cli_register["owner"]["user_id"],
            status="approved",
            role_name="Software Engineer",
            department_name="Technology"
        ))
        
        # Re-check user status
        db.refresh(user)
        assert user.status == "active"
        assert user.employee_id == "CLSE001"

    print("CLI Parity End-to-End Test passed.")

def main():
    try:
        reset_and_initialize_db()
        test_rest_auth_flow()
        test_cli_parity()
        print("\n====================================================")
        print("ALL E2E INTEGRATION & PARITY TESTS PASSED SUCCESSFULLY!")
        print("====================================================")
    except AssertionError as e:
        print(f"\nTEST FAILED: AssertionError: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nTEST FAILED: Unexpected Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
