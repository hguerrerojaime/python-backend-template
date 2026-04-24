import json
from requests_async import request, Response
from loguru import logger
from http import HTTPMethod
from httpx import AsyncClient
from typing import Dict, Callable, Any, Type, AsyncIterator, TypeVar


T = TypeVar("T")

ResponseParser = Callable[[Response], T]


def default_response_parser(response: Response) -> Any:
    return response.json()


AsyncStreamParser = Callable[[str], T]


def default_async_stream_parser(line: str) -> Any:
    return json.loads(line)


async def get(
    url: str,
    data: Dict = {},
    headers: Dict = {},
    response_parser: ResponseParser = default_response_parser,
) -> T:
    return await _make_request(
        method=HTTPMethod.GET,
        url=url,
        data=data,
        headers=headers,
        response_parser=response_parser,
    )


async def post(
    url: str,
    data: Dict = {},
    headers: Dict = {},
    response_parser: ResponseParser = default_response_parser,
) -> T:
    return await _make_request(
        method=HTTPMethod.POST,
        url=url,
        data=data,
        headers=headers,
        response_parser=response_parser,
    )


async def put(
    url: str,
    data: Dict = {},
    headers: Dict = {},
    response_parser: ResponseParser = default_response_parser,
) -> T:
    return await _make_request(
        method=HTTPMethod.PUT,
        url=url,
        data=data,
        headers=headers,
        response_parser=response_parser,
    )


async def patch(
    url: str,
    data: Dict = {},
    headers: Dict = {},
    response_parser: ResponseParser = default_response_parser,
) -> T:
    return await _make_request(
        method=HTTPMethod.PATCH,
        url=url,
        data=data,
        headers=headers,
        response_parser=response_parser,
    )


async def delete(
    url: str,
    data: Dict = {},
    headers: Dict = {},
    response_parser: ResponseParser = default_response_parser,
) -> T:
    return await _make_request(
        method=HTTPMethod.DELETE,
        url=url,
        data=data,
        headers=headers,
        response_parser=response_parser,
    )


async def _make_request(
    method: HTTPMethod,
    url: str,
    data: Dict = {},
    headers: Dict = {},
    response_parser: ResponseParser = default_response_parser,
) -> T:

    logger.info(
        "Making request [url={url} method={method} data={data} headers={headers}]",
        url=url,
        method=method.value,
        data=data,
        headers=headers,
    )

    data_kwargs = (
        {"json": data}
        if HTTPMethod(method) in [HTTPMethod.POST, HTTPMethod.PUT, HTTPMethod.PATCH]
        else {"params": data}
    )

    response = await request(
        method=method.value,
        url=url,
        headers=headers,
        **data_kwargs,
    )
    response.raise_for_status()
    return response_parser(response)


async def async_stream(
    method: HTTPMethod,
    url: str,
    data: Dict = {},
    headers: Dict = {},
    stream_parser: AsyncStreamParser = default_async_stream_parser,
    async_client_cls: Type[AsyncClient] = AsyncClient,
    timeout: int = 10,
) -> AsyncIterator[Any]:
    logger.info(
        "Making streaming request [url={url} method={method} data={data}]",
        url=url,
        method=method.value,
        data=data,
    )

    data_kwargs = (
        {"json": data}
        if HTTPMethod(method) in [HTTPMethod.POST, HTTPMethod.PUT, HTTPMethod.PATCH]
        else {"params": data}
    )

    async with async_client_cls(timeout=timeout) as client:
        async with client.stream(
            method=method.value,
            url=url,
            headers=headers,
            **data_kwargs,
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line:
                    yield stream_parser(line)
