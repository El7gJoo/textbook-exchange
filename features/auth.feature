Feature: Student Registration and Login

  Scenario: Student registers a new account successfully
    Given the application database is clean
    When the student registers with name "Youssef Ayman", email "youssef@ecu.edu.eg", and password "secret123"
    Then the student should see "Welcome, Youssef Ayman" on the home page

  Scenario: Student logs in with valid credentials
    Given the application database is clean
    And a student account exists with name "Ziad Sherif", email "ziad@ecu.edu.eg", and password "pass1234"
    When the student logs in with email "ziad@ecu.edu.eg" and password "pass1234"
    Then the student should see "Welcome, Ziad Sherif" on the home page
