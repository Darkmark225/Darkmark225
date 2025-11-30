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

    def test_battle_system(self, character_id):
        """Test battle system with AI opponent"""
        if not character_id:
            print("❌ No character ID provided for battle test")
            return False
            
        battle_data = {
            "character_id": character_id,
            "opponent_type": "ai",
            "battle_type": "arena"
        }
        
        success, response = self.run_test(
            "Battle System - Arena Battle",
            "POST",
            "battle",
            200,
            data=battle_data,
            timeout=30
        )
        
        if success and response:
            # Verify battle result structure
            required_fields = ['character_id', 'opponent_name', 'result', 'damage_dealt', 'damage_taken', 'gold_earned', 'exp_earned']
            for field in required_fields:
                if field not in response:
                    print(f"❌ Missing field in battle result: {field}")
                    return False
            
            print(f"✅ Battle completed: {response['result']} vs {response['opponent_name']}")
            print(f"   Damage dealt: {response['damage_dealt']}, taken: {response['damage_taken']}")
            print(f"   Rewards: {response['gold_earned']} gold, {response['exp_earned']} EXP")
            return True
        
        return False

    def test_missions_system(self):
        """Test missions system"""
        success, response = self.run_test(
            "Missions System - Get Missions",
            "GET",
            "missions",
            200
        )
        
        if success and isinstance(response, list):
            print(f"✅ Retrieved {len(response)} missions")
            
            # Verify mission structure
            if len(response) > 0:
                mission = response[0]
                required_fields = ['id', 'name', 'mission_type', 'difficulty', 'enemy_power_level', 'reward_gold', 'reward_exp']
                for field in required_fields:
                    if field not in mission:
                        print(f"❌ Missing field in mission: {field}")
                        return False
                
                print(f"   Sample mission: {mission['name']} ({mission['difficulty']}) - {mission['reward_gold']} gold")
            
            return True
        
        return False

    def test_shop_system(self):
        """Test shop equipment system"""
        success, response = self.run_test(
            "Shop System - Get Equipment",
            "GET",
            "shop/equipment",
            200
        )
        
        if success and isinstance(response, list):
            print(f"✅ Retrieved {len(response)} equipment items")
            
            # Verify equipment structure
            if len(response) > 0:
                equipment = response[0]
                required_fields = ['id', 'name', 'equipment_type', 'power_boost', 'defense_boost', 'price']
                for field in required_fields:
                    if field not in equipment:
                        print(f"❌ Missing field in equipment: {field}")
                        return False
                
                print(f"   Sample equipment: {equipment['name']} ({equipment['equipment_type']}) - {equipment['price']} gold")
            
            return True
        
        return False

    def test_equipment_purchase(self, character_id):
        """Test equipment purchase system"""
        if not character_id:
            print("❌ No character ID provided for purchase test")
            return False
        
        # First get equipment list
        success, equipment_list = self.run_test(
            "Get Equipment for Purchase Test",
            "GET",
            "shop/equipment",
            200
        )
        
        if not success or not equipment_list:
            print("❌ Could not retrieve equipment for purchase test")
            return False
        
        # Find cheapest equipment
        cheapest_item = min(equipment_list, key=lambda x: x['price'])
        
        success, response = self.run_test(
            f"Purchase Equipment - {cheapest_item['name']}",
            "POST",
            f"shop/buy/{character_id}/{cheapest_item['id']}",
            200
        )
        
        if success and response:
            print(f"✅ Equipment purchased successfully")
            print(f"   Remaining gold: {response.get('remaining_gold', 'N/A')}")
            return True
        
        return False

    def test_leaderboard_system(self):
        """Test leaderboard system"""
        success, response = self.run_test(
            "Leaderboard System",
            "GET",
            "leaderboard",
            200
        )
        
        if success and isinstance(response, list):
            print(f"✅ Retrieved leaderboard with {len(response)} players")
            
            # Verify leaderboard structure
            if len(response) > 0:
                player = response[0]
                required_fields = ['id', 'name', 'rank_points', 'power_level']
                for field in required_fields:
                    if field not in player:
                        print(f"❌ Missing field in leaderboard entry: {field}")
                        return False
                
                print(f"   Top player: {player['name']} with {player['rank_points']} rank points")
            
            return True
        
        return False

    def test_battle_history(self, character_id):
        """Test battle history system"""
        if not character_id:
            print("❌ No character ID provided for battle history test")
            return False
            
        success, response = self.run_test(
            f"Battle History - Character {character_id}",
            "GET",
            f"battle-history/{character_id}",
            200
        )
        
        if success and isinstance(response, list):
            print(f"✅ Retrieved battle history with {len(response)} battles")
            
            # Verify battle history structure if battles exist
            if len(response) > 0:
                battle = response[0]
                required_fields = ['character_id', 'opponent_name', 'result', 'battle_type', 'timestamp']
                for field in required_fields:
                    if field not in battle:
                        print(f"❌ Missing field in battle history: {field}")
                        return False
                
                print(f"   Latest battle: {battle['result']} vs {battle['opponent_name']}")
            
            return True
        
        return False

    def test_tournament_battle(self, character_id):
        """Test tournament battle system"""
        if not character_id:
            print("❌ No character ID provided for tournament test")
            return False
            
        battle_data = {
            "character_id": character_id,
            "opponent_type": "ai",
            "battle_type": "tournament"
        }
        
        success, response = self.run_test(
            "Tournament System - Ranked Battle",
            "POST",
            "battle",
            200,
            data=battle_data,
            timeout=30
        )
        
        if success and response:
            print(f"✅ Tournament battle completed: {response['result']}")
            print(f"   Battle type: {response['battle_type']}")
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
    print("🚀 Starting Universe Warriors Open World Game API Tests")
    print("=" * 60)
    
    tester = UniverseWarriorsAPITester()
    
    try:
        # Test 1: Root endpoint
        tester.test_root_endpoint()
        
        # Test 2: Create character with AI image
        success, character_id = tester.test_create_character()
        tester.test_character_id = character_id
        
        # Test 3: Get all characters
        tester.test_get_characters()
        
        # Test 4: Get specific character
        if character_id:
            tester.test_get_character_by_id(character_id)
        
        # Test 5: Test stat limits
        tester.test_stat_limits()
        
        # === GAME SYSTEM TESTS ===
        print("\n🎮 Testing Game Systems...")
        
        # Test 6: Battle System
        if character_id:
            tester.test_battle_system(character_id)
        
        # Test 7: Missions System
        tester.test_missions_system()
        
        # Test 8: Shop System
        tester.test_shop_system()
        
        # Test 9: Equipment Purchase (only if character has enough gold)
        if character_id:
            # Get character to check gold first
            success, char_data = tester.run_test(
                "Get Character Gold for Purchase Test",
                "GET", 
                f"characters/{character_id}",
                200
            )
            if success and char_data.get('gold', 0) >= 200:  # Minimum equipment price
                tester.test_equipment_purchase(character_id)
            else:
                print("⚠️ Skipping equipment purchase test - insufficient gold")
        
        # Test 10: Leaderboard System
        tester.test_leaderboard_system()
        
        # Test 11: Tournament Battle
        if character_id:
            tester.test_tournament_battle(character_id)
        
        # Test 12: Battle History
        if character_id:
            tester.test_battle_history(character_id)
        
    except KeyboardInterrupt:
        print("\n⚠️ Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        # Cleanup
        tester.cleanup_test_characters()
        
        # Print results
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
        
        if tester.tests_passed == tester.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print("❌ Some tests failed")
            return 1

if __name__ == "__main__":
    sys.exit(main())