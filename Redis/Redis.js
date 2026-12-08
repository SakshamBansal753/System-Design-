import {createClient} from "redis";
export const redisClent=createClient({
    url:"redis://localhost:6379"
})
redisClent.on("error",(err)=>{
    console.log("Redis Client Error",err)
})

export const connectredis=async()=>{
    await redisClent.connect();
    console.log("Redis connected")
}
