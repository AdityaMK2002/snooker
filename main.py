"""Start the snooker table in the browser."""
import argparse
import webbrowser

from viewer.server import create_server, warm_up

PORT = 8001


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()

    print("Preparing the physics...")
    warm_up()
    server = create_server(options.port)
    url = f"http://localhost:{options.port}"
    print(f"Table at {url} (Ctrl+C to stop)")
    if not options.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
