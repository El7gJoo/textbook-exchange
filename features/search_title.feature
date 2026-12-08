Feature: Search textbooks by title

  Scenario: Search available books by partial title
    Given the application database is clean
    And an available book exists with title "Linear Algebra Done Right", course code "MATH201", condition "New", and price "250"
    When the student searches by title "algebra"
    Then the search results should include book title "Linear Algebra Done Right"
