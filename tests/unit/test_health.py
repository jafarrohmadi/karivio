from application.usecases.health import CheckReadiness


class Probe:
    def __init__(self, result=True, error=None):
        self.result, self.error = result, error

    def ping(self):
        if self.error:
            raise self.error
        return self.result


def test_ready_only_when_the_database_answers():
    assert CheckReadiness(Probe(True)).execute() is True
    assert CheckReadiness(Probe(False)).execute() is False


def test_an_exception_means_not_ready_and_never_propagates():
    assert CheckReadiness(Probe(error=ConnectionError("host=10.0.0.5 password=secret"))).execute() is False
