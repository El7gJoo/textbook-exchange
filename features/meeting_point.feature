Feature: Choose a meeting point on campus

  Scenario: Buyer selects a valid campus meeting point for a book
    Given an available book titled "Operating Systems" with course code "CS301" exists
    When the buyer selects campus meeting point "Student Cafeteria" for the book
    Then the book meeting point should be "Student Cafeteria"
