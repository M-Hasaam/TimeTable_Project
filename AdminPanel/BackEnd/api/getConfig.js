import connectDB from "./db.js";
import Config from "./Config.js";

export default async function handler(req, res) {
  await connectDB();

  if (req.method !== "GET") {
    return res.status(405).json({ error: "Only GET allowed" });
    }

  const config = await Config.findOne();

  if (!config) {
    return res.status(200).json({
      semester: "Not Set",
      timetableJson: {},
      lastUpdated: null
    });
  }

  return res.status(200).json(config);
}
