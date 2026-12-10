Feature: Course Wish List
  As a logged-in student
  I want to save course codes and book titles to my wish list
  So that I can easily track textbooks needed for my courses

  Scenario: Student adds and views a course on their wish list
    Given a logged-in student is on the wish list page
    When the student adds course code "SET 312" with preferred title "Clean Architecture"
    Then "SET 312" should appear in the student's wish list