Feature: Seller Ratings
  As a student buyer
  I want to rate a seller after a book is marked as sold
  So that future buyers can see trusted seller feedback

  Scenario: Buyer submits a rating for a seller after handover
    Given a sold book listing exists from a seller
    When a logged-in buyer rates the seller 5 stars with comment "Smooth handover"
    Then the seller's average rating "5.0 / 5" should be displayed on the book page
