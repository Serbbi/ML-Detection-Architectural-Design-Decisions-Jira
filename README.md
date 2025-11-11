# ML-Ops
## Getting Started

1.  Create a .env using the template and fill the required values.

2.  To launch the application run:
```
docker compose up --build
```

## Additional Information
Please note that the application deployment currently relies on the backend being exposed through the docker network. 

In the future, it may be necessary to add a reverse proxy to ensure only 1 endpoint is exposed by the app.