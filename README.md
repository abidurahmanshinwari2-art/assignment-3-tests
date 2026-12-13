# SP22-BCS-108 Selenium tests

Headless Chrome tests for the SP22-BCS-108 Notes application.

The Jenkins pipeline on the application repository clones this repository and runs `pytest` inside the image built from this Dockerfile. Chrome is started with `--headless=new`.

There are 18 test cases.
