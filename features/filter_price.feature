Feature: Filter textbooks by price range
  As a buyer
  I want to filter available textbooks by minimum and maximum price
  So that I can find books within my budget

  Scenario: Filter available books within a valid price range
    Given available books exist with prices 100.0, 250.0, and 500.0
    When I filter books by price range from 100.0 to 300.0
    Then only books priced between 100.0 and 300.0 are returned

  Scenario: Reject invalid price range where minimum exceeds maximum
    When I filter books by price range from 400.0 to 100.0
    Then an invalid price range error is raised
    
