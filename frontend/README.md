# ML-Ops Frontend
This is the frontend which allows the user to interface with the backend system. The frontend is made up 1 page; the `HomePage` which houses all of the components/panels needed to interface with the backend.

## Main functionality
provides the facilities required for a user to input issues and classify them

Also has input validation and typing to ensure that the user does not submit breaking data to the backend.

The frontend also houses a websocket message consumer to allow asyncrhonpous updates from the backend.

## Project Structure

- frontend

| - README

| - ...docker related files...
    entry.sh used to update backend URL from env.

- frontend/ml-frontend

| - src
        The main code for the application is housed here.

| - ...config related files...
        The main package.json is housed here


# How to run
```
npm i && npm start
```