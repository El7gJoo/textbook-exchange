Feature: Seller Lists a Textbook for Sale

  Scenario: Logged-in seller lists a book with all required fields
    Given the application database is clean
    And a student account exists with name "Ziad Sherif", email "ziad@ecu.edu.eg", and password "pass1234"
    When the student logs in with email "ziad@ecu.edu.eg" and password "pass1234"
    And the seller lists a book with title "Algorithms", course code "CS202", condition "Like New", price "300", and photo "https://example.com/algo.jpg"
    Then the book "Algorithms" should be saved for course "CS202"
