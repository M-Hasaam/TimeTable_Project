import mongoose from "mongoose";

let cached = global.mongoose;

export default async function connectDB() {
  if (!cached) {
    cached = global.mongoose = mongoose.connect(process.env.MONGO_URL, {
      useNewUrlParser: true,
      useUnifiedTopology: true
    });
  }
  return cached;
}
