Feature: Moderator removes violating textbook listings
  As a platform moderator
  I want to delete violating textbook listings
  So that inappropriate or spam posts are removed from the marketplace

  Scenario: Moderator deletes a violating listing successfully
    Given the application database is clean
    And a student account exists with name "Seller Ali", email "seller@uni.edu", and password "password123"
    And a moderator account exists with name "Mod Youssef", email "mod@uni.edu", and password "password123"
    And "seller@uni.edu" has listed a book titled "Banned Spam Guide" for course "CS101"
    When moderator "mod@uni.edu" deletes the listing titled "Banned Spam Guide"
    Then the listing "Banned Spam Guide" should no longer exist in the marketplace

  Scenario: Regular student cannot delete a listing
    Given the application database is clean
    And a student account exists with name "Seller Ali", email "seller@uni.edu", and password "password123"
    And a student account exists with name "Student Sara", email "sara@uni.edu", and password "password123"
    And "seller@uni.edu" has listed a book titled "Clean Code" for course "CS305"
    When user "sara@uni.edu" attempts to delete the listing titled "Clean Code"
    Then the deletion should be forbidden and "Clean Code" remains listed