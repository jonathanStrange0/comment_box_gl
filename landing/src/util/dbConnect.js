// const Knex = require("knex");
// require("dotenv").config();

// const connectWithUnixSockets = (config) => {
//   // const dbSocketPath = process.env.DB_SOCKET_PATH || "/cloudsql";

//   // Establish a connection to the database

//   console.log("Database Mode: ", process.env.DB_MODE);
//   switch (process.env.DB_MODE) {
//     case "DEV":
//       return Knex({
//         client: "pg",
//         connection: {
//           user: process.env.DEV_DB_USER, // e.g. 'my-user'
//           password: process.env.DEV_DB_PASSWORD, // e.g. 'my-user-password'
//           database: process.env.DEV_DB_NAME, // e.g. 'my-database'
//           host: process.env.DEV_DB_HOST,
//           port: process.env.DB_PORT,
//         },
//         // ... Specify additional properties here.
//         ...config,
//       });

//     // case "TEST":
//     //   return Knex({
//     //     client: "pg",
//     //     connection: {
//     //       user: process.env.TESTING_DB_USER, // e.g. 'my-user'
//     //       password: process.env.TESTING_DB_PASS, // e.g. 'my-user-password'
//     //       database: process.env.TESTING_DB_NAME, // e.g. 'my-database'
//     //       host: `${dbSocketPath}/${process.env.TESTING_CLOUD_SQL_CONNECTION_NAME}`,
//     //     },
//     //     // ... Specify additional properties here.
//     //     ...config,
//     //   });

//     // case "PROD":
//     //   return Knex({
//     //     client: "pg",
//     //     connection: {
//     //       user: process.env.PROD_DB_USER, // e.g. 'my-user'
//     //       password: process.env.PROD_DB_PASS, // e.g. 'my-user-password'
//     //       database: process.env.PROD_DB_NAME, // e.g. 'my-database'
//     //       host: `${dbSocketPath}/${process.env.PROD_CLOUD_SQL_CONNECTION_NAME}`,
//     //     },
//     //     // ... Specify additional properties here.
//     //     ...config,
//     //   });

//     default:
//       break;
//   }
// };

// // Initialize Knex, a Node.js SQL query builder library with built-in connection pooling.
// const dbConnect = () => {
//   // Configure which instance and what database user to connect with.
//   // Remember - storing secrets in plaintext is potentially unsafe. Consider using
//   // something like https://cloud.google.com/kms/ to help keep secrets secret.
//   let config = { pool: {} };

//   // [START cloud_sql_postgres_knex_limit]
//   // 'max' limits the total number of concurrent connections this pool will keep. Ideal
//   // values for this setting are highly variable on app design, infrastructure, and database.
//   config.pool.max = 1000;
//   // 'min' is the minimum number of idle connections Knex maintains in the pool.
//   // Additional connections will be established to meet this value unless the pool is full.
//   config.pool.min = 1;
//   // [END cloud_sql_postgres_knex_limit]

//   // [START cloud_sql_postgres_knex_timeout]
//   // 'acquireTimeoutMillis' is the number of milliseconds before a timeout occurs when acquiring a
//   // connection from the pool. This is slightly different from connectionTimeout, because acquiring
//   // a pool connection does not always involve making a new connection, and may include multiple retries.
//   // when making a connection
//   config.pool.acquireTimeoutMillis = 60000; // 60 seconds
//   // 'createTimeoutMillis` is the maximum number of milliseconds to wait trying to establish an
//   // initial connection before retrying.
//   // After acquireTimeoutMillis has passed, a timeout exception will be thrown.
//   config.createTimeoutMillis = 30000; // 30 seconds
//   // 'idleTimeoutMillis' is the number of milliseconds a connection must sit idle in the pool
//   // and not be checked out before it is automatically closed.
//   config.idleTimeoutMillis = 500; // 0.5 second
//   // [END cloud_sql_postgres_knex_timeout]

//   // [START cloud_sql_postgres_knex_backoff]
//   // 'knex' uses a built-in retry strategy which does not implement backoff.
//   // 'createRetryIntervalMillis' is how long to idle after failed connection creation before trying again
//   config.createRetryIntervalMillis = 200; // 0.2 seconds
//   // [END cloud_sql_postgres_knex_backoff]

//   let knex;
//   if (process.env.DB_HOST) {
//     knex = connectWithTcp(config);
//   } else {
//     knex = connectWithUnixSockets(config);
//   }
//   return knex;
// };

// module.exports = { dbConnect };
