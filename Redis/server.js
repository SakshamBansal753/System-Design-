import express from "express";
import {connectredis,redisClent} from "./Redis.js";
const app=express();
app.use(express.json());
const PORT=3000;
const getUser=(id)=>{
    console.log("Fetching user from database")
    return{
        id:id,
        name:"Kirana",
        email:"Kirana@gmail.com"
    };
}
app.get("/user/:id",async(req,res)=>{
    try{
        const userId=req.params.id
        const cacheuser=await redisClent.get(`user:${userId}`)
        if(cacheuser){
            console.log("Hit.......")
            return res.json({
                source:"cache",
                data:JSON.parse(cacheuser)
            })
        }else{
            console.log("Miss.......")
            const user=await getUser(userId)
            await redisClent.set(
                `user:${userId}`,
                JSON.stringify(user),
                {
                    EX:300
                }
            )
            return res.json({
                source:'dB',
                data:user
            })
        }
    }catch(err){
        console.error(err);
        res.status(500).json({
            message: "Internal Server Error"
        });
    }
})
async function startServer() {
    try {
        await connectredis();

        app.listen(3000, () => {
            console.log("Server running on port 3000");
        });
    } catch (error) {
        console.error("Application startup failed:", error);
        process.exit(1);
    }
}

startServer();