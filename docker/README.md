# pgAdmin Docker Setup

This project provides a simple setup for running pgAdmin using Docker Compose.

## Prerequisites

- Docker installed on your machine.
- Docker Compose installed.

## Project Structure

```
pg-docker
├── docker-compose.yml
└── README.md
```

## Getting Started

1. Clone this repository or download the files to your local machine.

2. Navigate to the project directory:

   ```bash
   cd pgadmin-docker
   ```

3. Start the pgAdmin service using Docker Compose:

   ```bash
   docker-compose up -d
   ```

4. Access pgAdmin by opening your web browser and navigating to:

   ```
   http://localhost:5050
   ```

5. Log in using the following credentials:

   - Email: `admin@admin.com`
   - Password: `admin`

## Stopping the Service

To stop the pgAdmin service, run:

```bash
docker-compose down
```

## Customization

You can customize the environment variables in the `docker-compose.yml` file to change the default email and password or configure other settings as needed.

## License

This project is licensed under the MIT License.