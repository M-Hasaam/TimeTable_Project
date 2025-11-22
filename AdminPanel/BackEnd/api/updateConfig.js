import connectDB from "./db.js";
import Config from "./Config.js";

export default async function handler(req, res) {
  await connectDB();

  if (req.method !== "POST") {
    return res.status(405).json({ error: "Only POST allowed" });
  }

  const adminSecret = req.headers["x-admin-secret"];

  if (adminSecret !== process.env.ADMIN_SECRET) {
    return res.status(401).json({ error: "Unauthorized" });
  }

  const { semester, timetableJson } = req.body;

  if (!semester || !timetableJson) {
    return res.status(400).json({ error: "Missing fields" });
  }

  await Config.updateOne(
    {},
    {
      semester,
      timetableJson,
      lastUpdated: new Date()
    },
    { upsert: true }
  );

  return res.status(200).json({ success: true, message: "Saved successfully" });
}
