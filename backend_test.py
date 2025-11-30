import requests
import sys
import json
import time
from datetime import datetime

class UniverseWarriorsAPITester:
    def __init__(self, base_url="https://universe-fighters.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_character_ids = []
        self.test_character_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=120):
        """Run a single API test with configurable timeout"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"URL: {url}")
        
        try:
            start_time = time.time()
            
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)

            end_time = time.time()
            duration = end_time - start_time
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code} (Duration: {duration:.2f}s)")
                try:
                    return success, response.json()
                except:
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"Response: {response.text}")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out after {timeout} seconds")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_create_character(self):
        """Test character creation with AI image generation"""
        character_data = {
            "name": f"TestWarrior_{datetime.now().strftime('%H%M%S')}",
            "race": "Saiyan",
            "character_class": "Warrior",
            "strength": 50,
            "speed": 40,
            "ki_power": 60,
            "defense": 30,
            "agility": 70
        }
        
        print(f"Creating character with data: {character_data}")
        print("⏳ This may take up to 60 seconds for AI image generation...")
        
        success, response = self.run_test(
            "Create Character (with AI image)",
            "POST",
            "characters",
            200,
            data=character_data,
            timeout=120  # Long timeout for AI image generation
        )
        
        if success and response:
            # Verify power level calculation
            expected_power = (50*2 + 40*2 + 60*3 + 30*1.5 + 70*1.5)
            actual_power = response.get('power_level')
            
            print(f"Expected power level: {expected_power}")
            print(f"Actual power level: {actual_power}")
            
            if actual_power == int(expected_power):
                print("✅ Power level calculation correct")
            else:
                print("❌ Power level calculation incorrect")
                
            # Check if image was generated
            if response.get('image_base64'):
                print("✅ AI image generated successfully")
            else:
                print("⚠️ No AI image generated")
                
            # Store character ID for later tests
            character_id = response.get('id')
            if character_id:
                self.created_character_ids.append(character_id)
                
            return success, character_id
        
        return False, None

    def test_get_characters(self):
        """Test retrieving all characters"""
        success, response = self.run_test(
            "Get All Characters",
            "GET",
            "characters",
            200
        )
        
        if success and isinstance(response, list):
            print(f"✅ Retrieved {len(response)} characters")
            return success, response
        
        return False, []

    def test_get_character_by_id(self, character_id):
        """Test retrieving a specific character"""
        if not character_id:
            print("❌ No character ID provided for individual character test")
            return False
            
        success, response = self.run_test(
            f"Get Character by ID ({character_id})",
            "GET",
            f"characters/{character_id}",
            200
        )
        
        if success and response.get('id') == character_id:
            print("✅ Character retrieved successfully")
            return True
        
        return False

    def test_delete_character(self, character_id):
        """Test deleting a character"""
        if not character_id:
            print("❌ No character ID provided for deletion test")
            return False
            
        success, response = self.run_test(
            f"Delete Character ({character_id})",
            "DELETE",
            f"characters/{character_id}",
            200
        )
        
        return success

    def test_stat_limits(self):
        """Test character creation with maximum stat points (250)"""
        character_data = {
            "name": f"MaxStatWarrior_{datetime.now().strftime('%H%M%S')}",
            "race": "Android",
            "character_class": "Hybrid",
            "strength": 50,
            "speed": 50,
            "ki_power": 50,
            "defense": 50,
            "agility": 50  # Total: 250 points
        }
        
        success, response = self.run_test(
            "Create Character with Max Stats (250 points)",
            "POST",
            "characters",
            200,
            data=character_data,
            timeout=120
        )
        
        if success and response:
            character_id = response.get('id')
            if character_id:
                self.created_character_ids.append(character_id)
            return True
        
        return False

    def cleanup_test_characters(self):
        """Clean up test characters"""
        print(f"\n🧹 Cleaning up {len(self.created_character_ids)} test characters...")
        
        for character_id in self.created_character_ids:
            try:
                self.test_delete_character(character_id)
            except Exception as e:
                print(f"Warning: Failed to delete character {character_id}: {e}")

def main():
    print("🚀 Starting Universe Warriors API Tests")
    print("=" * 50)
    
    tester = UniverseWarriorsAPITester()
    
    try:
        # Test 1: Root endpoint
        tester.test_root_endpoint()
        
        # Test 2: Create character with AI image
        success, character_id = tester.test_create_character()
        
        # Test 3: Get all characters
        tester.test_get_characters()
        
        # Test 4: Get specific character
        if character_id:
            tester.test_get_character_by_id(character_id)
        
        # Test 5: Test stat limits
        tester.test_stat_limits()
        
        # Test 6: Delete character (will be done in cleanup)
        
    except KeyboardInterrupt:
        print("\n⚠️ Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        # Cleanup
        tester.cleanup_test_characters()
        
        # Print results
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
        
        if tester.tests_passed == tester.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print("❌ Some tests failed")
            return 1

if __name__ == "__main__":
    sys.exit(main())