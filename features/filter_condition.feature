Feature: Filter textbooks by condition

  Scenario: Filter available books by condition
    Given the application database is clean
    And an available book exists with title "Algorithms", course code "CS201", condition "New", and price "300"
    And an available book exists with title "Networks", course code "CS202", condition "Fair", and price "150"
    When the student filters books by condition "New"
    Then the filter results should include book title "Algorithms"
    And the filter results should not include book title "Networks"
