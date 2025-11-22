require('dotenv').config();
const express = require('express');
const { MongoClient, ObjectId } = require('mongodb');
const cors = require("cors");

const app = express();
const port = process.env.PORT || 3000;


app.use(cors());              // <-- CORS MUST BE HERE
app.use(express.json());      // <-- After CORS
app.use(express.json());

const client = new MongoClient(process.env.MONGO_URI);

async function connectDB() {
  await client.connect();
  console.log("MongoDB connected");
}
connectDB();

function protect(req, res) {
  const secret = req.headers['x-admin-secret'];
  if (secret !== process.env.ADMIN_SECRET) {
    res.status(401).json({ error: "Unauthorized" });
    return false;
  }
  return true;
}

function collectionRoutes(name) {
  const base = `/api/${name}`;

  app.get(base, async (req, res) => {
    try {
      const db = client.db("FAST_TimeTable_Admin");
      const data = await db.collection(name).find({}).toArray();
      res.json(data);
    } catch (err) {
      console.error(err);
      res.status(500).json({ error: "Failed" });
    }
  });

  app.get(`${base}/:id`, async (req, res) => {
    try {
      const db = client.db("FAST_TimeTable_Admin");
      const item = await db.collection(name).findOne({ _id: new ObjectId(req.params.id) });
      res.json(item || {});
    } catch (err) {
      console.error(err);
      res.status(500).json({ error: "Failed" });
    }
  });

  app.post(base, async (req, res) => {
    if (!protect(req, res)) return;
    try {
      const db = client.db("FAST_TimeTable_Admin");
      const result = await db.collection(name).insertOne(req.body);
      res.json({ ok: true, insertedId: result.insertedId });
    } catch (err) {
      console.error(err);
      res.status(500).json({ error: "Failed" });
    }
  });

  app.put(`${base}/:id`, async (req, res) => {
    if (!protect(req, res)) return;
    try {
      const db = client.db("FAST_TimeTable_Admin");
      await db.collection(name).updateOne(
        { _id: new ObjectId(req.params.id) },
        { $set: req.body }
      );
      res.json({ ok: true });
    } catch (err) {
      console.error(err);
      res.status(500).json({ error: "Failed" });
    }
  });

  app.delete(`${base}/:id`, async (req, res) => {
    if (!protect(req, res)) return;
    try {
      const db = client.db("FAST_TimeTable_Admin");
      await db.collection(name).deleteOne({ _id: new ObjectId(req.params.id) });
      res.json({ ok: true });
    } catch (err) {
      console.error(err);
      res.status(500).json({ error: "Failed" });
    }
  });
}

collectionRoutes("data");
collectionRoutes("toedit");
collectionRoutes("tohide");
collectionRoutes("links");

app.post("/api/replace/:name", async (req, res) => {
  if (!protect(req, res)) return;

  try {
    const name = req.params.name;
    const newData = req.body;

    if (!Array.isArray(newData)) {
      return res.status(400).json({ error: "Body must be an array" });
    }

    const db = client.db("FAST_TimeTable_Admin");
    const col = db.collection(name);

    await col.deleteMany({});
    if (newData.length > 0) {
      await col.insertMany(newData);
    }

    res.json({ ok: true, replaced: newData.length });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: "Failed to replace data" });
  }
});


app.use((req, res) => {
  res.send("Backend running");
});

app.listen(port, () => console.log(`Server running on port ${port}`));
