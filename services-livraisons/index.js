const { ApolloServer } = require("@apollo/server");
const { startStandaloneServer } = require("@apollo/server/standalone");
const mongoose = require("mongoose");

const MONGO_URI = process.env.MONGO_URI || "mongodb://mongo:27017/livraisons_db";
const PORT = parseInt(process.env.PORT || "4000");

// ── Mongoose Model ────────────────────────────────────────────────────────────

const coordinatesSchema = new mongoose.Schema({
  latitude: Number,
  longitude: Number,
  timestamp: { type: Date, default: Date.now },
});

const deliverySchema = new mongoose.Schema({
  orderId: { type: String, required: true },
  status: {
    type: String,
    enum: ["PENDING", "PICKED_UP", "IN_TRANSIT", "DELIVERED", "FAILED"],
    default: "PENDING",
  },
  driverName: String,
  gpsHistory: [coordinatesSchema],
  createdAt: { type: Date, default: Date.now },
  updatedAt: { type: Date, default: Date.now },
});

const Delivery = mongoose.model("Delivery", deliverySchema);

// ── GraphQL Schema ────────────────────────────────────────────────────────────

const typeDefs = `#graphql
  type Coordinates {
    latitude: Float!
    longitude: Float!
    timestamp: String!
  }

  type Delivery {
    id: ID!
    orderId: String!
    status: String!
    driverName: String
    gpsHistory: [Coordinates!]!
    createdAt: String!
    updatedAt: String!
  }

  type Query {
    deliveries: [Delivery!]!
    delivery(id: ID!): Delivery
    deliveryByOrder(orderId: String!): Delivery
    gpsHistory(deliveryId: ID!): [Coordinates!]!
  }

  type Mutation {
    createDelivery(orderId: String!, driverName: String): Delivery!
    updateStatus(id: ID!, status: String!): Delivery!
    addGpsCoordinate(deliveryId: ID!, latitude: Float!, longitude: Float!): Delivery!
    deleteDelivery(id: ID!): Boolean!
  }
`;

// ── Resolvers ─────────────────────────────────────────────────────────────────

const resolvers = {
  Query: {
    deliveries: async () => Delivery.find(),

    delivery: async (_, { id }) => Delivery.findById(id),

    deliveryByOrder: async (_, { orderId }) =>
      Delivery.findOne({ orderId }),

    gpsHistory: async (_, { deliveryId }) => {
      const delivery = await Delivery.findById(deliveryId);
      if (!delivery) throw new Error("Delivery not found");
      return delivery.gpsHistory;
    },
  },

  Mutation: {
    createDelivery: async (_, { orderId, driverName }) => {
      const delivery = new Delivery({ orderId, driverName });
      return delivery.save();
    },

    updateStatus: async (_, { id, status }) => {
      const delivery = await Delivery.findByIdAndUpdate(
        id,
        { status, updatedAt: new Date() },
        { new: true }
      );
      if (!delivery) throw new Error("Delivery not found");
      return delivery;
    },

    addGpsCoordinate: async (_, { deliveryId, latitude, longitude }) => {
      const delivery = await Delivery.findByIdAndUpdate(
        deliveryId,
        {
          $push: { gpsHistory: { latitude, longitude, timestamp: new Date() } },
          updatedAt: new Date(),
        },
        { new: true }
      );
      if (!delivery) throw new Error("Delivery not found");
      return delivery;
    },

    deleteDelivery: async (_, { id }) => {
      const result = await Delivery.findByIdAndDelete(id);
      return !!result;
    },
  },
};

// ── Server startup ────────────────────────────────────────────────────────────

async function start() {
  await mongoose.connect(MONGO_URI);
  console.log("Connected to MongoDB");

  const server = new ApolloServer({ typeDefs, resolvers });
  const { url } = await startStandaloneServer(server, {
    listen: { port: PORT },
  });
  console.log(`Service Livraisons (GraphQL) ready at ${url}`);
}

start().catch((err) => {
  console.error("Startup error:", err);
  process.exit(1);
});
