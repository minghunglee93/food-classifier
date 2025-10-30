"""
Test script for Food Classification API
Tests all endpoints and functionality
"""

import requests
import json
from pathlib import Path
import time

# Configuration
API_URL = "http://localhost:8000"
TEST_IMAGE_PATH = "test_pizza.jpg"  # Replace with your test image


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("Testing Health Check...")
    print("="*60)
    
    response = requests.get(f"{API_URL}/health")
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Health check passed")
        print(f"  Status: {data['status']}")
        print(f"  Model loaded: {data['model_loaded']}")
        print(f"  Timestamp: {data['timestamp']}")
        return True
    else:
        print(f"✗ Health check failed: {response.status_code}")
        return False


def test_get_classes():
    """Test get classes endpoint"""
    print("\n" + "="*60)
    print("Testing Get Classes...")
    print("="*60)
    
    response = requests.get(f"{API_URL}/classes")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Successfully retrieved {data['total']} classes")
        print(f"  Sample classes: {data['classes'][:5]}")
        return True
    else:
        print(f"✗ Get classes failed: {response.status_code}")
        return False


def test_single_prediction(image_path):
    """Test single image prediction"""
    print("\n" + "="*60)
    print("Testing Single Prediction...")
    print("="*60)
    
    if not Path(image_path).exists():
        print(f"✗ Test image not found: {image_path}")
        print("  Please provide a valid test image")
        return False
    
    # Prepare request
    files = {'file': open(image_path, 'rb')}
    params = {'top_k': 5}
    
    # Make request and measure time
    start_time = time.time()
    response = requests.post(
        f"{API_URL}/predict",
        files=files,
        params=params
    )
    end_time = time.time()
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Prediction successful")
        print(f"  Filename: {data['filename']}")
        print(f"  Inference time: {(end_time - start_time)*1000:.2f}ms")
        print(f"\n  Top Prediction: {data['top_prediction']}")
        print(f"  Confidence: {data['confidence']:.2%}\n")
        print("  All predictions:")
        for i, pred in enumerate(data['predictions'], 1):
            print(f"    {i}. {pred['class']}: {pred['confidence']:.2%}")
        return True
    else:
        print(f"✗ Prediction failed: {response.status_code}")
        print(f"  Error: {response.text}")
        return False


def test_batch_prediction(image_paths):
    """Test batch prediction"""
    print("\n" + "="*60)
    print("Testing Batch Prediction...")
    print("="*60)
    
    # Filter existing images
    existing_images = [p for p in image_paths if Path(p).exists()]
    
    if not existing_images:
        print("✗ No valid test images found")
        return False
    
    # Prepare request
    files = [('files', open(img, 'rb')) for img in existing_images]
    params = {'top_k': 3}
    
    # Make request
    start_time = time.time()
    response = requests.post(
        f"{API_URL}/predict_batch",
        files=files,
        params=params
    )
    end_time = time.time()
    
    # Close files
    for _, file in files:
        file.close()
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Batch prediction successful")
        print(f"  Total images: {data['total_images']}")
        print(f"  Total time: {(end_time - start_time)*1000:.2f}ms")
        print(f"  Avg time per image: {(end_time - start_time)*1000/len(existing_images):.2f}ms\n")
        
        for result in data['results']:
            if result['success']:
                print(f"  {result['filename']}: {result['top_prediction']} ({result['confidence']:.2%})")
            else:
                print(f"  {result['filename']}: ERROR - {result['error']}")
        return True
    else:
        print(f"✗ Batch prediction failed: {response.status_code}")
        print(f"  Error: {response.text}")
        return False


def test_error_handling():
    """Test error handling with invalid inputs"""
    print("\n" + "="*60)
    print("Testing Error Handling...")
    print("="*60)
    
    tests_passed = 0
    total_tests = 3
    
    # Test 1: Invalid file type
    print("\n  Test 1: Invalid file type")
    try:
        files = {'file': ('test.txt', b'not an image', 'text/plain')}
        response = requests.post(f"{API_URL}/predict", files=files)
        if response.status_code == 400:
            print("    ✓ Correctly rejected invalid file type")
            tests_passed += 1
        else:
            print(f"    ✗ Expected 400, got {response.status_code}")
    except Exception as e:
        print(f"    ✗ Error: {e}")
    
    # Test 2: Invalid top_k parameter
    print("\n  Test 2: Invalid top_k parameter")
    try:
        if Path(TEST_IMAGE_PATH).exists():
            files = {'file': open(TEST_IMAGE_PATH, 'rb')}
            response = requests.post(
                f"{API_URL}/predict",
                files=files,
                params={'top_k': 100}  # Too large
            )
            if response.status_code == 400:
                print("    ✓ Correctly rejected invalid top_k")
                tests_passed += 1
            else:
                print(f"    ✗ Expected 400, got {response.status_code}")
        else:
            print("    ⊘ Skipped (no test image)")
            total_tests -= 1
    except Exception as e:
        print(f"    ✗ Error: {e}")
    
    # Test 3: Batch size limit
    print("\n  Test 3: Batch size limit")
    try:
        if Path(TEST_IMAGE_PATH).exists():
            # Try to send 15 images (limit is 10)
            files = [('files', open(TEST_IMAGE_PATH, 'rb')) for _ in range(15)]
            response = requests.post(f"{API_URL}/predict_batch", files=files)
            
            # Close files
            for _, f in files:
                f.close()
            
            if response.status_code == 400:
                print("    ✓ Correctly rejected oversized batch")
                tests_passed += 1
            else:
                print(f"    ✗ Expected 400, got {response.status_code}")
        else:
            print("    ⊘ Skipped (no test image)")
            total_tests -= 1
    except Exception as e:
        print(f"    ✗ Error: {e}")
    
    print(f"\n  Error handling tests: {tests_passed}/{total_tests} passed")
    return tests_passed == total_tests


def test_performance(image_path, num_requests=10):
    """Test API performance with multiple requests"""
    print("\n" + "="*60)
    print(f"Testing Performance ({num_requests} requests)...")
    print("="*60)
    
    if not Path(image_path).exists():
        print(f"✗ Test image not found: {image_path}")
        return False
    
    latencies = []
    
    for i in range(num_requests):
        files = {'file': open(image_path, 'rb')}
        
        start_time = time.time()
        response = requests.post(f"{API_URL}/predict", files=files)
        end_time = time.time()
        
        if response.status_code == 200:
            latencies.append((end_time - start_time) * 1000)
        else:
            print(f"✗ Request {i+1} failed")
    
    if latencies:
        print(f"✓ Performance test completed")
        print(f"  Total requests: {len(latencies)}")
        print(f"  Avg latency: {sum(latencies)/len(latencies):.2f}ms")
        print(f"  Min latency: {min(latencies):.2f}ms")
        print(f"  Max latency: {max(latencies):.2f}ms")
        print(f"  Median latency: {sorted(latencies)[len(latencies)//2]:.2f}ms")
        return True
    else:
        print("✗ All requests failed")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("FOOD CLASSIFICATION API TEST SUITE")
    print("="*60)
    print(f"API URL: {API_URL}")
    print(f"Test Image: {TEST_IMAGE_PATH}")
    
    results = {}
    
    # Run tests
    results['Health Check'] = test_health_check()
    results['Get Classes'] = test_get_classes()
    results['Single Prediction'] = test_single_prediction(TEST_IMAGE_PATH)
    results['Error Handling'] = test_error_handling()
    
    # Optional tests
    if Path(TEST_IMAGE_PATH).exists():
        results['Batch Prediction'] = test_batch_prediction([TEST_IMAGE_PATH] * 3)
        results['Performance'] = test_performance(TEST_IMAGE_PATH, num_requests=5)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! API is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the errors above.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("Make sure the API is running at", API_URL)
        print("\nStart the API with: python app.py")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
