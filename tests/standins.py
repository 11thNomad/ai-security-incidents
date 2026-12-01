"""Stand-ins for the network and for the clock, for the tests of the fetch
command.

The fetch command takes two things as Python arguments: the handler that
opens an `https` address, and what gives the time. A test passes the two
stand-ins here. `StandIn` answers from memory and opens no connection. It
also notes every request, so a test can say exactly what the command asked
for and with which user agent.

Nothing here can be reached from a data file, from the command line or from
the environment. The command's own code builds the real handler unless a
test hands it this one.

Every host here is invented and ends in `.example`.

Written by an AI builder session (Claude) in step E3.
"""

from __future__ import annotations

import datetime
import email.message
import io
import urllib.error
import urllib.request
import urllib.response
from dataclasses import dataclass

UTC = datetime.timezone.utc


@dataclass(frozen=True)
class Asked:
    """One request the command made."""

    method: str
    address: str
    host: str
    headers: dict[str, str]
    timeout: object


class StandIn(urllib.request.BaseHandler):
    """Stands where the handler that opens an `https` address stands.

    `answers` gives, for an address, a status and a body, or a status, a body
    and headers, or an error to raise. An address it does not know gets no
    answer, as from a server that is not there.
    """

    def __init__(self, answers: dict[str, object] | None = None) -> None:
        self.answers = dict(answers or {})
        self.asked: list[Asked] = []

    def https_open(self, request: urllib.request.Request) -> urllib.response.addinfourl:
        self.asked.append(
            Asked(
                request.get_method(),
                request.full_url,
                request.host,
                dict(request.header_items()),
                request.timeout,
            )
        )
        answer = self.answers.get(request.full_url)
        if answer is None:
            raise urllib.error.URLError("the stand-in knows no such address")
        if isinstance(answer, BaseException):
            raise answer
        status, body, *rest = answer
        headers = email.message.Message()
        for name, value in (rest[0] if rest else {}).items():
            headers[name] = value
        response = urllib.response.addinfourl(io.BytesIO(body), headers, request.full_url, status)
        response.msg = "invented"
        return response

    @property
    def addresses(self) -> list[str]:
        """The address of each request, in the order asked."""
        return [asked.address for asked in self.asked]


class Clock:
    """Gives a time that moves on by a fixed step each time it is asked."""

    def __init__(self, start: str, step: float = 1.0) -> None:
        self.now = datetime.datetime.fromisoformat(start).replace(tzinfo=UTC)
        self.step = datetime.timedelta(seconds=step)

    def __call__(self) -> datetime.datetime:
        given = self.now
        self.now += self.step
        return given
