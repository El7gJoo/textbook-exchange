Feature: Search books by course code

  Scenario: Search available books using lowercase and padded course code
    Given available books exist for course code "CS201"
    When I search for books with course code "  cs201  "
    Then the search results should contain "Intro to Algorithms"