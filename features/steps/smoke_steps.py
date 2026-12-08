from behave import given, then


@given("the project environment is initialized")
def step_env_initialized(context):
    context.ready = True


@then("the test runner executes successfully")
def step_runner_executes(context):
    assert context.ready is True
