Feature: Reserve an available book
  As a buyer
  I want to reserve an available book
  So that nobody else takes it before I meet the seller

  Background:
    Given the application database is clean
    And a student account exists with name "Seller Ali", email "seller@uni.edu", and password "password123"
    And a student account exists with name "Buyer Sara", email "buyer@uni.edu", and password "password123"
    And "seller@uni.edu" has listed an available book titled "Software Engineering" for course "CS 312"

  Scenario: Logged-in buyer reserves an available book
    When "buyer@uni.edu" reserves the book titled "Software Engineering"
    Then the reservation succeeds and the book shows as "Reserved"

  Scenario: Reserving an already reserved book is rejected
    Given "buyer@uni.edu" has already reserved the book titled "Software Engineering"
    And a student account exists with name "Buyer Omar", email "omar@uni.edu", and password "password123"
    When "omar@uni.edu" reserves the book titled "Software Engineering"
    Then the reservation is rejected with message "This book is already reserved."

  Scenario: Seller cannot reserve their own book
    When "seller@uni.edu" reserves the book titled "Software Engineering"
    Then the reservation is rejected with message "You cannot reserve your own book."
